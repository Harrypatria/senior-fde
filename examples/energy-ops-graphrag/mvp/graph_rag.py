"""GraphRAG core for downstream energy operations.

Local search (anchor + 2-hop ego) and global search (community rollup)
over the nodes.csv + links.csv ontology. Pure CPU, no external APIs.

Public surface per SRD:
    load_graph, build_index, local_search, global_search, resolve_entity
"""
from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import networkx as nx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass
class SearchResult:
    query: str
    mode: str
    anchors: list[str] = field(default_factory=list)
    neighbours: list[str] = field(default_factory=list)
    edges_used: list[tuple[str, str, str]] = field(default_factory=list)
    summary: str = ""

    @property
    def nodes_used(self) -> list[str]:
        return list(dict.fromkeys(self.anchors + self.neighbours))


def load_graph(data_dir: str | Path) -> nx.DiGraph:
    data_dir = Path(data_dir)
    G = nx.DiGraph()
    with open(data_dir / "nodes.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            G.add_node(
                r["id"],
                label=r["label"],
                type=r["type"],
                segment=r["segment"],
                color=r["color"],
                radius=int(r["radius"]),
                description=r["description"],
            )
    with open(data_dir / "links.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            G.add_edge(r["source"], r["target"], label=r["label"])
    return G


def build_index(G: nx.DiGraph):
    ids = list(G.nodes)
    texts = [f"{G.nodes[i]['label']}. {G.nodes[i]['description']}" for i in ids]
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1, max_df=0.95)
    matrix = vec.fit_transform(texts)
    return {"ids": ids, "vec": vec, "matrix": matrix}


def _anchors(index, query: str, k: int) -> list[tuple[str, float]]:
    q = index["vec"].transform([query])
    sims = cosine_similarity(q, index["matrix"])[0]
    ranked = sorted(zip(index["ids"], sims), key=lambda x: -x[1])
    return [(i, float(s)) for i, s in ranked if s > 0][:k]


def resolve_entity(G: nx.DiGraph, index, label_query: str) -> list[dict]:
    """SYS-02 disambiguation. Returns all candidates tagged with type and segment."""
    out: list[dict] = []
    for nid, _ in _anchors(index, label_query, k=10):
        n = G.nodes[nid]
        out.append({"id": nid, "label": n["label"], "type": n["type"], "segment": n["segment"]})
    return out


def local_search(G: nx.DiGraph, index, query: str, radius: int = 2, k: int = 3) -> SearchResult:
    """SYS-01. Anchor by TF-IDF, then expand an ego-graph of given radius."""
    result = SearchResult(query=query, mode="local")
    anchors = _anchors(index, query, k=k)
    if not anchors:
        result.summary = "No anchor nodes matched the query."
        return result
    result.anchors = [i for i, _ in anchors]

    reached: set[str] = set(result.anchors)
    edges: list[tuple[str, str, str]] = []
    undirected = G.to_undirected(as_view=True)
    for aid in result.anchors:
        ego = nx.ego_graph(undirected, aid, radius=radius)
        for n in ego.nodes:
            if n != aid:
                reached.add(n)
        for u, v in ego.edges:
            if G.has_edge(u, v):
                edges.append((u, G.edges[u, v]["label"], v))
            elif G.has_edge(v, u):
                edges.append((v, G.edges[v, u]["label"], u))

    result.neighbours = sorted(reached - set(result.anchors))
    result.edges_used = sorted(set(edges))

    lines = [f"Local answer for: {query}"]
    for aid in result.anchors:
        n = G.nodes[aid]
        lines.append(f"- Anchor: {n['label']} [{n['type']} / {n['segment']}]")
    lines.append(f"- {len(result.neighbours)} neighbours within {radius} hops.")
    if result.edges_used:
        preview = ", ".join(f"{s} -{r}-> {t}" for s, r, t in result.edges_used[:6])
        lines.append(f"- Edges used (first 6 of {len(result.edges_used)}): {preview}")
    result.summary = "\n".join(lines)
    return result


def communities(G: nx.DiGraph) -> dict[str, list[str]]:
    by_seg: dict[str, list[str]] = defaultdict(list)
    for nid, n in G.nodes(data=True):
        by_seg[n["segment"]].append(nid)
    return dict(sorted(by_seg.items()))


def _pick_community(G: nx.DiGraph, index, query: str) -> str | None:
    tokens = query.lower()
    comms = communities(G)
    for seg in comms:
        if seg.lower() in tokens:
            return seg
    anchors = _anchors(index, query, k=1)
    if not anchors:
        return None
    return G.nodes[anchors[0][0]]["segment"]


def global_search(G: nx.DiGraph, index, query: str) -> SearchResult:
    """SYS-03. Return a community rollup."""
    result = SearchResult(query=query, mode="global")
    seg = _pick_community(G, index, query)
    if seg is None:
        result.summary = "Could not map the query to a community."
        return result
    comms = communities(G)
    members = comms.get(seg, [])
    result.anchors = members

    edges: list[tuple[str, str, str]] = []
    member_set = set(members)
    for u, v, data in G.edges(data=True):
        if u in member_set or v in member_set:
            edges.append((u, data["label"], v))
    result.edges_used = sorted(set(edges))

    by_type: dict[str, list[str]] = defaultdict(list)
    for mid in members:
        by_type[G.nodes[mid]["type"]].append(G.nodes[mid]["label"])
    lines = [f"Community rollup for segment: {seg}"]
    for t in ("segment", "product", "process", "system", "organization"):
        if by_type.get(t):
            lines.append(f"- {t.title()}s ({len(by_type[t])}): {', '.join(sorted(by_type[t]))}")
    lines.append(f"- Edges touching this community: {len(result.edges_used)}")
    result.summary = "\n".join(lines)
    return result
