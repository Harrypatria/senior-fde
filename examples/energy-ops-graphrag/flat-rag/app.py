"""Traditional Flat RAG over downstream energy operations CSV data.

Zero external APIs, no .env, no Ollama. Pure scikit-learn TF-IDF retrieval
plus a template-based summariser. Deliberately kept flat so the limits on
multi-hop questions are visible.

Run from examples/energy-ops-graphrag/flat-rag/:

    pip install -r requirements.txt
    streamlit run app.py
"""
from __future__ import annotations

import csv
from pathlib import Path

import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DATA = Path(__file__).resolve().parent.parent / "data"


@st.cache_data(show_spinner=False)
def load_corpus() -> list[dict]:
    rows: list[dict] = []
    with open(DATA / "nodes.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append(
                {
                    "id": r["id"],
                    "label": r["label"],
                    "type": r["type"],
                    "segment": r["segment"],
                    "text": f"{r['label']} ({r['type']}, segment {r['segment']}): {r['description']}",
                }
            )
    return rows


@st.cache_resource(show_spinner=False)
def build_index(corpus: list[dict]):
    texts = [r["text"] for r in corpus]
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1, max_df=0.95)
    matrix = vec.fit_transform(texts)
    return vec, matrix


def retrieve(query: str, vec, matrix, corpus, k: int = 5):
    if not query.strip():
        return []
    q = vec.transform([query])
    sims = cosine_similarity(q, matrix)[0]
    ranked = sorted(zip(sims, corpus), key=lambda x: -x[0])[:k]
    return [(float(s), r) for s, r in ranked if s > 0]


def template_summary(query: str, hits):
    if not hits:
        return "No relevant rows found. Try a simpler keyword."
    parts = [f"Top {len(hits)} matches for: {query}"]
    for score, r in hits:
        parts.append(f"- {r['label']} [{r['type']} / {r['segment']}] (score {score:.2f})")
    parts.append("")
    parts.append(
        "This summary is just a ranked list. It cannot chain reasoning across rows, "
        "cannot follow the relationships in links.csv, and cannot answer multi-hop "
        "questions like 'which supplier feeds the process that controls SAF output'."
    )
    return "\n".join(parts)


st.set_page_config(page_title="Flat RAG · Energy Ops", layout="wide", initial_sidebar_state="collapsed")

_CSS = """
<style>
:root {
  --ink-900:#1C1917; --ink-700:#44403C; --ink-500:#78716C; --ink-400:#A8A29E;
  --ink-200:#E7E5E4; --ink-100:#F5F5F4; --ink-50:#FAFAF9; --paper:#FFFFFF;
}
html, body, [data-testid="stAppViewContainer"] { background: var(--ink-50) !important; color: var(--ink-900) !important; font-family:'Inter',-apple-system,'Segoe UI',Roboto,sans-serif; }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1240px; padding-top: 1.75rem; padding-bottom: 3rem; }
h1 { font-size: 22px !important; font-weight: 600 !important; letter-spacing: -.01em; color: var(--ink-900) !important; margin-bottom: 4px !important; }
h2 { font-size: 12px !important; font-weight: 600 !important; text-transform: uppercase; letter-spacing:.06em; color: var(--ink-500) !important; margin-top: 18px !important; }
h3 { font-size: 14px !important; font-weight: 600 !important; color: var(--ink-700) !important; }
.stCaption, [data-testid="stCaptionContainer"] { color: var(--ink-500) !important; }
.stTextInput > div > div > input { background: var(--paper) !important; border:1px solid var(--ink-200) !important; border-radius:10px !important; color: var(--ink-900) !important; }
.stTextInput > div > div > input:focus { border-color: var(--ink-900) !important; box-shadow: 0 0 0 3px rgba(28,25,23,.08) !important; }
pre, code, .stCode { font-family:'JetBrains Mono', monospace !important; font-size:12.5px !important; }
.stCode > div { background: var(--paper) !important; border:1px solid var(--ink-200) !important; border-radius:10px !important; color: var(--ink-900) !important; }
.stTable, .stDataFrame { border:1px solid var(--ink-200); border-radius:10px; overflow:hidden; background: var(--paper); }
.stTable table, .stDataFrame table { font-size:12px; font-family:'Inter', sans-serif; }
.stTable th, .stDataFrame th { background: var(--ink-100) !important; color: var(--ink-500) !important; font-weight:500 !important; font-size:10.5px !important; text-transform:uppercase; letter-spacing:.06em; }
.stTable td, .stDataFrame td { color: var(--ink-700) !important; }
.streamlit-expanderHeader, [data-testid="stExpander"] summary { background: var(--paper) !important; border:1px solid var(--ink-200) !important; border-radius:10px !important; font-size:13px !important; font-weight:500 !important; color: var(--ink-900) !important; }
[data-testid="stExpander"] { border: 0 !important; }
hr, [data-testid="stDividerHorizontalLine"] { border-color: var(--ink-200) !important; background: var(--ink-200) !important; }
.stSlider > div > div { color: var(--ink-500) !important; }
#MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden; height: 0; }
.fde-brand { display:inline-flex; align-items:center; gap:8px; font-size:11px; font-weight:500; color:var(--ink-500); font-family:'JetBrains Mono', monospace; letter-spacing:.04em; text-transform:uppercase; padding:4px 10px; background:var(--paper); border:1px solid var(--ink-200); border-radius:999px; margin-bottom:16px; }
.fde-brand::before { content:""; width:5px; height:5px; border-radius:50%; background:var(--ink-500); }
</style>
"""
st.markdown(_CSS, unsafe_allow_html=True)
from _shadcn import inject as _inject_shadcn
_inject_shadcn(st)
st.markdown('<div class="fde-brand">Track A · no FDE pipeline</div>', unsafe_allow_html=True)
st.title("Flat RAG over downstream energy operations")
st.caption("TF-IDF on 50 node descriptions. No graph, no multi-hop, no LLM. Baseline for comparison with Track B.")

corpus = load_corpus()
vec, matrix = build_index(corpus)

query = st.text_input(
    "Ask a question about segments, products, processes, systems, or counterparties",
    value="Which supplier provides crude to the refinery?",
)
k = st.slider("How many rows to retrieve", 1, 10, 5)

if query:
    hits = retrieve(query, vec, matrix, corpus, k=k)

    st.subheader("Retrieved rows")
    st.table(
        [
            {
                "score": f"{s:.3f}",
                "id": r["id"],
                "label": r["label"],
                "type": r["type"],
                "segment": r["segment"],
            }
            for s, r in hits
        ]
    )

    st.subheader("Template summary")
    st.code(template_summary(query, hits), language="text")

    st.subheader("Known limitations")
    st.markdown(
        "- **Single-hop only.** The index scores each row independently. "
        "Links in `links.csv` are ignored.\n"
        "- **No entity resolution.** 'Natural Gas' appears as a segment and a product. "
        "Flat RAG cannot disambiguate.\n"
        "- **No community summaries.** Questions that need a cross-segment rollup "
        "('what does Integrated Planning coordinate?') get fragmented row lists."
    )

with st.expander("Why this exists"):
    st.markdown(
        "This Track A app is the **baseline**. It was built without the `senior-fde` "
        "skill pipeline. No `docs/`, no spec gate, no verification. It shows what you get "
        "when you treat retrieval as a text-similarity lookup over a flat CSV. "
        "Compare it to Track B (`../mvp/app.py`), which rides the full FDE pipeline "
        "and uses the graph structure the flat index throws away."
    )
