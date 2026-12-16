# Software Requirements Document: GraphRAG for downstream energy ops

## 1. Traceability

Every BRD requirement maps to exactly one SYS-XX that owns its mechanism.

| BRD | SYS | Mechanism |
|-----|-----|-----------|
| REQ-01 Multi-hop traversal | SYS-01 | `networkx.ego_graph` with radius 2 plus BFS up to radius 3 on `graph_rag.local_search`. |
| REQ-02 Entity disambiguation | SYS-02 | TF-IDF match returns all candidates; `graph_rag.resolve_entity` tags each with `type` and `segment`. |
| REQ-03 Community rollup | SYS-03 | Precomputed community map keyed on `segment`; `graph_rag.global_search` emits a rollup card per community. |
| REQ-04 Provenance | SYS-04 | Every return payload includes `nodes_used: list[id]` and `edges_used: list[(src, rel, tgt)]`. UI renders them. |
| REQ-05 Local-first retrieval | SYS-05 | Dependencies pinned to `networkx`, `scikit-learn`, `streamlit`. No network I/O at runtime except localhost. |

## 2. Data model

- `Node(id, label, type, segment, color, radius, description)` loaded from
  `data/nodes.csv`.
- `Edge(source, target, label)` loaded from `data/links.csv`, interpreted
  as directed.
- `Community(segment)` derived from the `segment` column; members are all
  nodes with that segment value.

## 3. API surface (intra-process, no HTTP)

- `load_graph(data_dir) -> nx.DiGraph`
- `local_search(G, index, query, radius=2, k=5) -> SearchResult`
- `global_search(G, index, query, k=3) -> SearchResult`
- `SearchResult = {query, mode, anchors, neighbours, edges_used, summary}`
  where `summary` is template-generated text, never model-generated.

## 4. Non-functional requirements

- Cold start (CSV load + index + community cache): under one second on a
  2020-era laptop CPU.
- Query latency for either search mode: under 300 ms at 50 nodes, under
  3 seconds at 500 nodes.
- Deterministic output. Same query, same CSV, same answer. No randomness.

## 5. Governance

- Retrieval provenance is mandatory. A payload missing `nodes_used` or
  `edges_used` is a test failure, not a warning.
- The published `graphrag` PyPI library is referenced as the inspiration
  for local vs global search; it is not imported because it requires an
  LLM endpoint which SYS-05 forbids.
