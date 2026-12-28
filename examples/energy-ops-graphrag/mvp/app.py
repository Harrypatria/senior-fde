"""Streamlit chatbot for the GraphRAG MVP (Track B, built with senior-fde).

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

# -- Design tokens: monochrome light surface, type-specific node hues ------
NODE_COLORS = {
    "segment":      "#44403C",  # stone-700, organisational roots
    "product":      "#1D4ED8",  # blue-700, tangible flows
    "process":      "#B45309",  # amber-700, operational verbs
    "system":       "#6D28D9",  # violet-700, digital assets
    "organization": "#047857",  # emerald-700, external counterparties
}
EDGE_IDLE = "#D6D3D1"
EDGE_HOT = "#1C1917"

_CSS = """
<style>
:root {
  --ink-900:#1C1917; --ink-700:#44403C; --ink-500:#78716C; --ink-400:#A8A29E;
  --ink-200:#E7E5E4; --ink-100:#F5F5F4; --ink-50:#FAFAF9; --paper:#FFFFFF;
  --seg:#44403C; --prod:#1D4ED8; --proc:#B45309; --sys:#6D28D9; --org:#047857;
}
html, body, [data-testid="stAppViewContainer"] {
  background: var(--ink-50) !important; color: var(--ink-900) !important;
  font-family:'Inter',-apple-system,'Segoe UI',Roboto,sans-serif;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1440px; padding-top: 1.5rem; padding-bottom: 7rem; }

h1 { font-size: 22px !important; font-weight: 600 !important; letter-spacing: -.01em; margin: 0 0 4px !important; color: var(--ink-900) !important; }
h2 { font-size: 11px !important; font-weight: 600 !important; text-transform: uppercase; letter-spacing: .08em; color: var(--ink-500) !important; margin: 4px 0 8px !important; }
h3 { font-size: 13px !important; font-weight: 600 !important; color: var(--ink-700) !important; margin: 0 0 6px !important; }
.stCaption, [data-testid="stCaptionContainer"] { color: var(--ink-500) !important; }

/* Chat bubbles — Claude/ChatGPT pattern */
[data-testid="stChatMessage"] {
  background: transparent !important;
  padding: 10px 0 !important;
  border: 0 !important;
  gap: 12px !important;
}
[data-testid="stChatMessage"] [data-testid="stChatMessageContent"] {
  background: var(--paper);
  border: 1px solid var(--ink-200);
  border-radius: 12px;
  padding: 12px 14px;
  font-size: 14px;
  line-height: 1.55;
  color: var(--ink-900);
  max-width: 820px;
}
[data-testid="stChatMessage"][data-testid*="user"] [data-testid="stChatMessageContent"] {
  background: var(--ink-100);
  border-color: var(--ink-200);
}
[data-testid="stChatMessageAvatar"] {
  background: var(--ink-900) !important; color: var(--paper) !important;
  border-radius: 8px !important; width: 28px !important; height: 28px !important;
}

/* Chat input — sticky composer */
[data-testid="stChatInput"] {
  background: transparent !important;
}
[data-testid="stChatInput"] > div {
  background: var(--paper) !important;
  border: 1px solid var(--ink-200) !important;
  border-radius: 14px !important;
  box-shadow: 0 2px 8px rgba(28,25,23,.04);
}
[data-testid="stChatInput"] textarea {
  background: transparent !important;
  color: var(--ink-900) !important;
  font-size: 14px !important;
  font-family: 'Inter', sans-serif !important;
}

/* Inputs (for the resolver box) */
.stTextInput > div > div > input {
  background: var(--paper) !important; border:1px solid var(--ink-200) !important;
  border-radius: 10px !important; color: var(--ink-900) !important;
}
.stTextInput > div > div > input:focus { border-color: var(--ink-900) !important; box-shadow: 0 0 0 3px rgba(28,25,23,.08) !important; }

/* Segmented control */
div[role="radiogroup"] {
  background: var(--paper); border: 1px solid var(--ink-200);
  border-radius: 10px; padding: 3px; gap: 2px; display: inline-flex !important;
}
div[role="radiogroup"] label {
  background: transparent; border-radius: 7px; padding: 6px 12px !important;
  font-size: 12px !important; font-weight: 500; color: var(--ink-500) !important;
  margin: 0 !important; border: 0 !important;
}
div[role="radiogroup"] label:has(input:checked) {
  background: var(--ink-900) !important; color: var(--paper) !important;
}
div[role="radiogroup"] label > div:first-child { display: none; }

/* Code + tables */
pre, code, .stCode { font-family:'JetBrains Mono', monospace !important; font-size:12.5px !important; }
.stCode > div { background: var(--ink-50) !important; border:1px solid var(--ink-200) !important; border-radius:10px !important; color: var(--ink-900) !important; }
.stTable, .stDataFrame { border:1px solid var(--ink-200); border-radius:10px; overflow:hidden; background: var(--paper); }
.stTable table, .stDataFrame table { font-size:12px; font-family:'Inter', sans-serif; }
.stTable th, .stDataFrame th { background: var(--ink-100) !important; color: var(--ink-500) !important; font-weight:500 !important; font-size:10.5px !important; text-transform:uppercase; letter-spacing:.06em; }
.stTable td, .stDataFrame td { color: var(--ink-700) !important; }

/* Expanders */
.streamlit-expanderHeader, [data-testid="stExpander"] summary {
  background: var(--paper) !important; border:1px solid var(--ink-200) !important;
  border-radius: 10px !important; font-size:13px !important; font-weight:500 !important; color: var(--ink-900) !important;
}
[data-testid="stExpander"] { border: 0 !important; }

hr, [data-testid="stDividerHorizontalLine"] { border-color: var(--ink-200) !important; background: var(--ink-200) !important; }

/* Hide Streamlit chrome */
#MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden; height: 0; }

/* Brand pill + legend */
.fde-brand { display:inline-flex; align-items:center; gap:8px; font-size:11px; font-weight:500;
  color:var(--ink-500); font-family:'JetBrains Mono', monospace; letter-spacing:.04em;
  text-transform:uppercase; padding:4px 10px; background:var(--paper);
  border:1px solid var(--ink-200); border-radius:999px; margin-bottom:12px; }
.fde-brand::before { content:""; width:5px; height:5px; border-radius:50%; background:var(--ink-900); }
.legend { display:flex; flex-wrap:wrap; gap:8px; margin:0 0 12px; }
.legend .chip { display:inline-flex; align-items:center; gap:6px; font-size:11px; font-weight:500;
  color:var(--ink-700); padding:3px 9px; background:var(--paper);
  border:1px solid var(--ink-200); border-radius:999px; font-family:'JetBrains Mono', monospace; }
.legend .chip::before { content:""; width:7px; height:7px; border-radius:50%; }
.legend .seg::before  { background: var(--seg); }
.legend .prod::before { background: var(--prod); }
.legend .proc::before { background: var(--proc); }
.legend .sys::before  { background: var(--sys); }
.legend .org::before  { background: var(--org); }

/* Suggested-prompt buttons */
.stButton button {
  background: var(--paper) !important; color: var(--ink-700) !important;
  border: 1px solid var(--ink-200) !important; border-radius: 999px !important;
  padding: 4px 12px !important; font-size: 12px !important; font-weight: 500 !important;
  box-shadow: none !important;
}
.stButton button:hover { background: var(--ink-100) !important; color: var(--ink-900) !important; border-color: var(--ink-300) !important; }

/* Responsive: stack graph under chat on narrow screens */
@media (max-width: 960px) {
  .block-container { padding-left: .75rem !important; padding-right: .75rem !important; }
  [data-testid="stChatMessage"] [data-testid="stChatMessageContent"] { max-width: 100%; }
}
</style>
"""
st.markdown(_CSS, unsafe_allow_html=True)
from _shadcn import inject as _inject_shadcn
_inject_shadcn(st)


@st.cache_resource(show_spinner=False)
def bootstrap():
    G = load_graph(DATA)
    index = build_index(G)
    pos = nx.spring_layout(G, seed=42, k=0.9, iterations=60)
    return G, index, pos


G, index, pos = bootstrap()


def answer(query: str, mode: str):
    """Route the query through local or global search and return the result."""
    if mode.startswith("Local"):
        return local_search(G, index, query, radius=2, k=3)
    return global_search(G, index, query)


def render_graph(result=None, height=560):
    """Monochrome base + type-colored nodes. When result is set, highlight used nodes/edges."""
    used_nodes = set(result.nodes_used) if result else set()
    used_edges = {tuple(sorted((s, t))) for s, _, t in result.edges_used} if result else set()

    # Edges: hot vs idle
    edge_idle_x, edge_idle_y, edge_hot_x, edge_hot_y = [], [], [], []
    for u, v in G.edges:
        x0, y0 = pos[u]; x1, y1 = pos[v]
        if tuple(sorted((u, v))) in used_edges:
            edge_hot_x += [x0, x1, None]; edge_hot_y += [y0, y1, None]
        else:
            edge_idle_x += [x0, x1, None]; edge_idle_y += [y0, y1, None]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=edge_idle_x, y=edge_idle_y, mode="lines",
                             line=dict(width=0.6, color=EDGE_IDLE), hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=edge_hot_x, y=edge_hot_y, mode="lines",
                             line=dict(width=2.0, color=EDGE_HOT), hoverinfo="skip", showlegend=False))

    # One trace per node-type so the Plotly legend doubles as the colour key.
    for ntype, color in NODE_COLORS.items():
        xs, ys, texts, sizes, lines, opacities = [], [], [], [], [], []
        for nid, data in G.nodes(data=True):
            if data["type"] != ntype:
                continue
            x, y = pos[nid]
            xs.append(x); ys.append(y)
            texts.append(f"<b>{data['label']}</b><br>{data['type']} · {data['segment']}")
            if used_nodes and nid in used_nodes:
                sizes.append(18); lines.append("#FFFFFF"); opacities.append(1.0)
            elif used_nodes:
                sizes.append(8); lines.append(EDGE_IDLE); opacities.append(0.35)
            else:
                sizes.append(11); lines.append("#FFFFFF"); opacities.append(0.95)
        if xs:
            fig.add_trace(go.Scatter(
                x=xs, y=ys, mode="markers", name=ntype.capitalize(),
                marker=dict(color=color, size=sizes, line=dict(width=1.1, color=lines), opacity=opacities),
                text=texts, hoverinfo="text",
            ))

    fig.update_layout(
        showlegend=True,
        legend=dict(orientation="h", y=-0.03, x=0, font=dict(size=11, color="#44403C"),
                    bgcolor="rgba(255,255,255,0)", bordercolor="rgba(0,0,0,0)"),
        margin=dict(l=8, r=8, t=8, b=36),
        paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        height=height,
    )
    return fig


# ----- State ---------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_result" not in st.session_state:
    st.session_state.last_result = None

# ----- Header --------------------------------------------------------------
st.markdown('<div class="fde-brand">Track B · Senior FDE pipeline</div>', unsafe_allow_html=True)
st.title("GraphRAG over downstream energy operations")
st.caption("Ask questions in plain English. The retriever walks the knowledge graph. Every answer shows the nodes and edges it used as provenance.")

# ----- Two-column layout: chat (left, 3/5) + graph (right, 2/5) ------------
left, right = st.columns([3, 2], gap="large")

with left:
    mode = st.radio(
        "Search mode",
        ["Local (multi-hop)", "Global (community rollup)"],
        horizontal=True,
        label_visibility="collapsed",
        key="mode",
    )

    # Message history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("nodes"):
                with st.expander(f"Provenance · {len(msg['nodes'])} nodes, {len(msg['edges'])} edges"):
                    st.markdown("**Nodes used**")
                    st.table(msg["nodes"])
                    st.markdown("**Edges used**")
                    st.table(msg["edges"])

    # Suggested prompts (shown when chat is empty)
    if not st.session_state.messages:
        st.markdown("<h2>Try asking</h2>", unsafe_allow_html=True)
        cols = st.columns(3)
        suggestions = [
            "Which supplier provides crude to downstream refining?",
            "What does Integrated Planning coordinate across segments?",
            "Trace the flow from upstream wellhead to retail distribution.",
        ]
        for i, s in enumerate(suggestions):
            if cols[i].button(s, key=f"sugg-{i}"):
                st.session_state._pending = s
                st.rerun()

with right:
    st.markdown("<h2>Knowledge graph</h2>", unsafe_allow_html=True)
    st.markdown(
        '<div class="legend">'
        '<span class="chip seg">segment</span>'
        '<span class="chip prod">product</span>'
        '<span class="chip proc">process</span>'
        '<span class="chip sys">system</span>'
        '<span class="chip org">organization</span>'
        '</div>',
        unsafe_allow_html=True,
    )
    st.plotly_chart(
        render_graph(st.session_state.last_result, height=560),
        use_container_width=True,
        config={"displayModeBar": False},
    )
    if st.session_state.last_result:
        st.caption(
            f"Highlighted: {len(st.session_state.last_result.nodes_used)} nodes, "
            f"{len(st.session_state.last_result.edges_used)} edges · SYS-04 provenance"
        )

# ----- Composer (sticky at bottom) ----------------------------------------
pending = st.session_state.pop("_pending", None)
user_input = st.chat_input("Ask about segments, products, processes, systems, or counterparties")
query = pending or user_input

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    result = answer(query, st.session_state.get("mode", "Local (multi-hop)"))
    st.session_state.last_result = result
    nodes_tbl = [
        {"id": nid, "label": G.nodes[nid]["label"], "type": G.nodes[nid]["type"],
         "segment": G.nodes[nid]["segment"],
         "role": "anchor" if nid in result.anchors else "neighbour"}
        for nid in result.nodes_used
    ]
    edges_tbl = [{"source": s, "relation": r, "target": t} for s, r, t in result.edges_used]
    st.session_state.messages.append({
        "role": "assistant",
        "content": result.summary,
        "nodes": nodes_tbl,
        "edges": edges_tbl,
    })
    st.rerun()

# ----- Supplementary panels (collapsed by default) -------------------------
st.divider()

with st.expander("Entity disambiguation · SYS-02"):
    label_query = st.text_input("Label that may collide (try 'Natural Gas')", value="Natural Gas")
    if label_query:
        candidates = resolve_entity(G, index, label_query)
        st.table(candidates[:10])

with st.expander("Communities · SYS-03"):
    st.table([
        {"segment": seg, "members": len(ms),
         "node_ids": ", ".join(ms[:6]) + ("..." if len(ms) > 6 else "")}
        for seg, ms in communities(G).items()
    ])

with st.expander("Why this exists"):
    st.markdown(
        "This Track B app rides the full senior-fde pipeline. Every mechanism maps to a SYS-XX in `SRD.md`, "
        "every answer carries provenance (nodes and edges used), and the spec gate blocked code until "
        "`validate_spec.py --target-phase 07-MVP` exited zero. Compare to `../flat-rag/app.py` to see the gap."
    )
