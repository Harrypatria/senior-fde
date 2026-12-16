"""Streamlit app for the GraphRAG MVP (Track B, built with senior-fde).

Run from examples/energy-ops-graphrag/mvp/:
    pip install -r requirements.txt
    streamlit run app.py
"""
from __future__ import annotations

import math
from pathlib import Path

import networkx as nx
import plotly.graph_objects as go
import streamlit as st

from graph_rag import (
    build_index,
    communities,
    global_search,
    load_graph,
    local_search,
    resolve_entity,
)

DATA = Path(__file__).resolve().parent.parent / "data"

st.set_page_config(page_title="GraphRAG. Energy Ops", layout="wide")
st.title("GraphRAG over downstream energy operations")
st.caption("Local (anchor + 2 hops) and global (community rollup) search. Built with senior-fde.")


@st.cache_resource(show_spinner=False)
def bootstrap():
    G = load_graph(DATA)
    index = build_index(G)
    pos = nx.spring_layout(G, seed=42, k=0.9, iterations=60)
    return G, index, pos


G, index, pos = bootstrap()

mode = st.radio("Search mode", ["Local (multi-hop)", "Global (community rollup)"], horizontal=True)
query = st.text_input(
    "Ask a question",
    value="Which supplier provides crude to downstream refining?",
)

if query:
    if mode.startswith("Local"):
        result = local_search(G, index, query, radius=2, k=3)
    else:
        result = global_search(G, index, query)

    col1, col2 = st.columns([3, 2])

    with col1:
        st.subheader("Answer")
        st.code(result.summary, language="text")

        st.subheader("Provenance: nodes used (SYS-04)")
        st.table(
            [
                {
                    "id": nid,
                    "label": G.nodes[nid]["label"],
                    "type": G.nodes[nid]["type"],
                    "segment": G.nodes[nid]["segment"],
                    "role": "anchor" if nid in result.anchors else "neighbour",
                }
                for nid in result.nodes_used
            ]
        )

        st.subheader("Provenance: edges used (SYS-04)")
        st.table([{"source": s, "relation": r, "target": t} for s, r, t in result.edges_used])

    with col2:
        st.subheader("Graph view")
        used_nodes = set(result.nodes_used)
        used_edges = {(s, t) for s, _, t in result.edges_used}

        xs, ys, texts, colors, sizes = [], [], [], [], []
        for nid in G.nodes:
            x, y = pos[nid]
            xs.append(x)
            ys.append(y)
            n = G.nodes[nid]
            texts.append(f"{n['label']}<br>{n['type']} / {n['segment']}")
            colors.append(n["color"] if nid in used_nodes else "rgba(180,180,180,0.35)")
            sizes.append(n["radius"] * 1.6 if nid in used_nodes else n["radius"])

        edge_x, edge_y = [], []
        for u, v in G.edges:
            if (u, v) in used_edges or (v, u) in used_edges:
                continue
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            edge_x += [x0, x1, None]
            edge_y += [y0, y1, None]
        hot_edge_x, hot_edge_y = [], []
        for u, v in used_edges:
            if u in pos and v in pos:
                x0, y0 = pos[u]
                x1, y1 = pos[v]
                hot_edge_x += [x0, x1, None]
                hot_edge_y += [y0, y1, None]

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(x=edge_x, y=edge_y, mode="lines",
                       line=dict(width=0.6, color="rgba(160,160,160,0.3)"), hoverinfo="skip")
        )
        fig.add_trace(
            go.Scatter(x=hot_edge_x, y=hot_edge_y, mode="lines",
                       line=dict(width=2.2, color="#1a6aaa"), hoverinfo="skip")
        )
        fig.add_trace(
            go.Scatter(x=xs, y=ys, mode="markers", marker=dict(color=colors, size=sizes,
                       line=dict(width=1, color="white")), text=texts, hoverinfo="text")
        )
        fig.update_layout(
            showlegend=False,
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            height=560,
        )
        st.plotly_chart(fig, use_container_width=True)

st.divider()

with st.expander("Entity disambiguation (SYS-02)"):
    label_query = st.text_input("Enter a label that may collide (try 'Natural Gas')", value="Natural Gas")
    if label_query:
        candidates = resolve_entity(G, index, label_query)
        st.table(candidates[:10])

with st.expander("Communities (SYS-03)"):
    st.table(
        [
            {"segment": seg, "members": len(ms), "node_ids": ", ".join(ms[:6]) + ("..." if len(ms) > 6 else "")}
            for seg, ms in communities(G).items()
        ]
    )

with st.expander("Why this exists"):
    st.markdown(
        "This Track B app rides the full senior-fde pipeline. Every mechanism maps to a SYS-XX in `SRD.md`, "
        "every answer carries provenance (nodes + edges used), and the spec gate blocked code "
        "until `validate_spec.py --target-phase 07-MVP` exited zero. Compare to `../flat-rag/app.py` to see the gap."
    )
