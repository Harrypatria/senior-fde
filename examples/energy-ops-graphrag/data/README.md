# Data

Both tracks read the same CSVs.

## `nodes.csv`

50 entities across 10 segments and 5 types. Columns: `id,label,type,segment,color,radius,description`. `color` and `radius` carry the visual tokens from the source `node.js` (`NCOL`, `NRAD`) so the Track B Streamlit view is pixel-faithful to the original.

| Type | Count |
|---|---|
| segment | 10 |
| product | 12 |
| process | 12 |
| system | 8 |
| organization | 8 |
| **Total** | **50** |

## `links.csv`

66 directed edges. Columns: `source,target,relation`. Edges express operational, contractual, and control relationships (`SUPPLIES`, `PRODUCES`, `MONITORS`, `COORDINATES`, ...).

## Why these CSVs instead of the JS

- They are text, so git diffs are human-readable.
- They can be reloaded by any analyst into Excel, DuckDB, or Neo4j without a Node toolchain.
- They are the single source of truth for both tracks. Flat RAG indexes rows; GraphRAG loads them into `networkx`.

## Reproducing from the original JS

The one-off converter lives at the top of this showcase folder in commit history. Keep the CSVs as the authoritative dataset; regenerate only when the JS source is updated upstream.
