"""Streamlit app for the GraphRAG MVP (Track B, built with senior-fde).

Run from examples/energy-ops-graphrag/mvp/:
    pip install -r requirements.txt
    streamlit run app.py
"""
from __future__ import annotations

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

st.set_page_config(
    page_title="GraphRAG · Energy Ops",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -- Design system (monochrome light, Claude/Perplexity-ish) --------------
_CSS = """
<style>
:root {
  --ink-900:#1C1917; --ink-700:#44403C; --ink-500:#78716C; --ink-400:#A8A29E;
  --ink-200:#E7E5E4; --ink-100:#F5F5F4; --ink-50:#FAFAF9; --paper:#FFFFFF;
}
html, body, [data-testid="stAppViewContainer"] {
  background: var(--ink-50) !important;
  color: var(--ink-900) !important;
  font-family: 'Inter', -apple-system, 'Segoe UI', Roboto, sans-serif;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1360px; padding-top: 1.75rem; padding-bottom: 3rem; }

/* Headings */
h1, h2, h3 { color: var(--ink-900) !important; letter-spacing: -.01em; }
h1 { font-size: 22px !important; font-weight: 600 !important; margin-bottom: 4px !important; }
h2 { font-size: 12px !important; font-weight: 600 !important; text-transform: uppercase; letter-spacing: .06em; color: var(--ink-500) !important; margin-top: 14px !important; }
h3 { font-size: 14px !important; font-weight: 600 !important; color: var(--ink-700) !important; }

/* Captions and body */
.stCaption, [data-testid="stCaptionContainer"] { color: var(--ink-500) !important; }
p, span, label, div { color: var(--ink-700); }

/* Inputs */
.stTextInput > div > div > input {
  background: var(--paper) !important;
  border: 1px solid var(--ink-200) !important;
  border-radius: 10px !important;
  color: var(--ink-900) !important;
  box-shadow: 0 1px 2px rgba(28,25,23,.03);
}
.stTextInput > div > div > input:focus { border-color: var(--ink-900) !important; box-shadow: 0 0 0 3px rgba(28,25,23,.08) !important; }

/* Radio -> segmented control */
div[role="radiogroup"] {
  background: var(--paper);
  border: 1px solid var(--ink-200);
  border-radius: 10px;
  padding: 3px;
  gap: 2px;
  display: inline-flex !important;
}
div[role="radiogroup"] label {
  background: transparent; border-radius: 7px; padding: 6px 12px !important;
  font-size: 12px !important; font-weight: 500; color: var(--ink-500) !important;
  margin: 0 !important; border: 0 !important;
}
div[role="radiogroup"] label[data-checked="true"],
div[role="radiogroup"] label:has(input:checked) {
  background: var(--ink-900) !important; color: var(--paper) !important;
}
div[role="radiogroup"] label > div:first-child { display: none; }

/* Code block (answer) */
pre, code, .stCode { font-family: 'JetBrains Mono', monospace !important; font-size: 12.5px !important; }
.stCode > div, pre code {
  background: var(--paper) !important; border: 1px solid var(--ink-200) !important;
  border-radius: 10px !important; color: var(--ink-900) !important;
}

/* Tables */
.stTable, .stDataFrame {
  border: 1px solid var(--ink-200); border-radius: 10px; overflow: hidden; background: var(--paper);
}
.stTable table, .stDataFrame table { font-size: 12px; font-family: 'Inter', sans-serif; }
.stTable th, .stDataFrame th {
  background: var(--ink-100) !important; color: var(--ink-500) !important;
  font-weight: 500 !important; font-size: 10.5px !important;
  text-transform: uppercase; letter-spacing: .06em;
}
.stTable td, .stDataFrame td { color: var(--ink-700) !important; }

/* Expanders */
.streamlit-expanderHeader, [data-testid="stExpander"] summary {
  background: var(--paper) !important; border: 1px solid var(--ink-200) !important;
  border-radius: 10px !important; font-size: 13px !important; font-weight: 500 !important;
  color: var(--ink-900) !important;
}
[data-testid="stExpander"] { border: 0 !important; }

/* Divider */
hr, [data-testid="stDividerHorizontalLine"] { border-color: var(--ink-200) !important; background: var(--ink-200) !important; }

/* Hide Streamlit chrome */
#MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden; height: 0; }

/* Brand pill */
.fde-brand { display:inline-flex; align-items:center; gap:8px; font-size:11px; font-weight:500;
  color:var(--ink-500); font-family:'JetBrains Mono', monospace; letter-spacing:.04em;
  text-transform:uppercase; padding:4px 10px; background:var(--paper);
  border:1px solid var(--ink-200); border-radius:999px; margin-bottom:16px; }
.fde-brand::before { content:""; width:5px; height:5px; border-radius:50%; background:var(--ink-900); }
</style>
"""
st.markdown(_CSS, unsafe_allow_html=True)

st.markdown('<div class="fde-brand">Track B · Senior FDE pipeline</div>', unsafe_allow_html=True)
st.title("GraphRAG over downstream energy operations")
st.caption("Local search traverses anchor + two hops. Global search rolls up by community. Every answer carries nodes and edges used as provenance.")


@st.cache_resource(show_spinner=False)
def bootstrap():
    G = load_graph(DATA)
    index = build_index(G)
    pos = nx.spring_layout(G, seed=42, k=0.9, iterations=60)
    return G, index, pos


G, index, pos = bootstrap()

mode = st.radio(
    "Search mode",
    ["Local (multi-hop)", "Global (community rollup)"],
    horizontal=True,
    label_visibility="collapsed",
)
query = st.text_input(
    "Ask a question",
    value="Which supplier provides crude to downstream refining?",
    label_visibility="visible",
)

if query:
    if mode.startswith("Local"):
        result = local_search(G, index, query, radius=2, k=3)
    else:
        result = global_search(G, index, query)

    col1, col2 = st.columns([3, 2], gap="large")

    with col1:
        st.subheader("Answer")
        st.code(result.summary, language="text")

        st.subheader("Nodes used · SYS-04 provenance")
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

        st.subheader("Edges used · SYS-04 provenance")
        st.table([{"source": s, "relation": r, "target": t} for s, r, t in result.edges_used])

    with col2:
        st.subheader("Knowledge graph")
        used_nodes = set(result.nodes_used)
        used_edges = {(s, t) for s, _, t in result.edges_used}

        # Monochrome palette: used = ink-900, unused = ink-300
        INK_900, INK_500, INK_300, INK_100 = "#1C1917", "#78716C", "#D6D3D1", "#F5F5F4"

        xs, ys, texts, colors, sizes, lines = [], [], [], [], [], []
        for nid in G.nodes:
            x, y = pos[nid]
            xs.append(x); ys.append(y)
            n = G.nodes[nid]
            texts.append(f"{n['label']}<br>{n['type']} / {n['segment']}")
            if nid in used_nodes:
                colors.append(INK_900); sizes.append(16); lines.append("#FFFFFF")
            else:
                colors.append(INK_300); sizes.append(8); lines.append(INK_100)

        edge_x, edge_y, hot_x, hot_y = [], [], [], []
        for u, v in G.edges:
            x0, y0 = pos[u]; x1, y1 = pos[v]
            if (u, v) in used_edges or (v, u) in used_edges:
                hot_x += [x0, x1, None]; hot_y += [y0, y1, None]
            else:
                edge_x += [x0, x1, None]; edge_y += [y0, y1, None]

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=edge_x, y=edge_y, mode="lines",
                                 line=dict(width=0.6, color=INK_300), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=hot_x, y=hot_y, mode="lines",
                                 line=dict(width=2.0, color=INK_900), hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="markers",
                                 marker=dict(color=colors, size=sizes, line=dict(width=1.2, color=lines)),
                                 text=texts, hoverinfo="text"))
        fig.update_layout(
            showlegend=False,
            margin=dict(l=8, r=8, t=8, b=8),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            height=520,
        )
        st.plotly_chart(fig, use_container_width=True)

st.divider()

with st.expander("Entity disambiguation · SYS-02"):
    label_query = st.text_input("Label that may collide (try 'Natural Gas')", value="Natural Gas")
    if label_query:
        candidates = resolve_entity(G, index, label_query)
        st.table(candidates[:10])

with st.expander("Communities · SYS-03"):
    st.table(
        [
            {"segment": seg, "members": len(ms), "node_ids": ", ".join(ms[:6]) + ("..." if len(ms) > 6 else "")}
            for seg, ms in communities(G).items()
        ]
    )

with st.expander("Why this exists"):
    st.markdown(
        "This Track B app rides the full senior-fde pipeline. Every mechanism maps to a SYS-XX in `SRD.md`, "
        "every answer carries provenance (nodes and edges used), and the spec gate blocked code "
        "until `validate_spec.py --target-phase 07-MVP` exited zero. Compare to `../flat-rag/app.py` to see the gap."
    )
