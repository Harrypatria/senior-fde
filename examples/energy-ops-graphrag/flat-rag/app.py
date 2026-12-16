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


st.set_page_config(page_title="Flat RAG. Energy Ops", layout="wide")
st.title("Flat RAG over downstream energy operations")
st.caption("TF-IDF on 50 node descriptions. No graph, no multi-hop, no LLM.")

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
