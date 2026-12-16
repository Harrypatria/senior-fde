# Flat RAG (Track A, no FDE)

Baseline. Built from a one-shot prompt with no specification, no spec gate,
no verification. It treats the two CSVs as independent documents and uses
TF-IDF cosine similarity to rank rows against a query.

## Run

```bash
cd examples/energy-ops-graphrag/flat-rag
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501/.

## What it does

1. Reads `../data/nodes.csv` and joins label + type + segment + description per row.
2. Builds a TF-IDF matrix with unigrams and bigrams.
3. Retrieves the top-K rows by cosine similarity.
4. Prints a template summary and a visible limitations block.

## What it cannot do

- Follow edges in `../data/links.csv` (multi-hop reasoning).
- Resolve entities that share names (Natural Gas segment vs product).
- Roll up by community (segment level summaries).
- Trace cross-segment dependencies such as supplier -> crude -> intake -> blending -> product.

These are the exact gaps Track B (`../mvp/app.py`, built with the `senior-fde`
pipeline) is designed to close.
