# Implementation plan: three waves

## Wave 1. Graph core (SYS-01, SYS-02, SYS-04, SYS-05)

| Task | SYS | File | Acceptance check |
|------|-----|------|------------------|
| T1.1 Loader | SYS-05 | `mvp/graph_rag.py::load_graph` | Returns `nx.DiGraph` with 50 nodes and 66 edges. |
| T1.2 TF-IDF index | SYS-02 | `mvp/graph_rag.py::build_index` | Vectorises `label + description` for every node. |
| T1.3 Local search | SYS-01 | `mvp/graph_rag.py::local_search` | For `"crude supply to refinery"` returns anchor `seg-ds` and reaches `org-sara`, `org-ptns` within 2 hops. |
| T1.4 Entity resolver | SYS-02 | `mvp/graph_rag.py::resolve_entity` | Query `"Natural Gas"` returns both `seg-gas` and `prod-natgas`, each with `type` and `segment`. |
| T1.5 Provenance | SYS-04 | `mvp/graph_rag.py::SearchResult` | Every result carries non-empty `nodes_used` and `edges_used` fields. |

## Wave 2. Community rollup (SYS-03)

| Task | SYS | File | Acceptance check |
|------|-----|------|------------------|
| T2.1 Community cache | SYS-03 | `mvp/graph_rag.py::communities` | Ten keys, one per segment value; member lists sum to 50 minus `Cross-Segment` bridge members. |
| T2.2 Global search | SYS-03 | `mvp/graph_rag.py::global_search` | For `"what does Integrated Planning coordinate"` returns `seg-int` community and the nine COORDINATES edges. |

## Wave 3. Streamlit UI (SYS-04 presentation layer)

| Task | SYS | File | Acceptance check |
|------|-----|------|------------------|
| T3.1 App shell | SYS-04 | `mvp/app.py` | Streamlit page with mode toggle Local/Global and a query box. |
| T3.2 Answer card | SYS-04 | `mvp/app.py` | Renders summary, anchors table, edges list with source, label, target. |
| T3.3 Graph view | SYS-04 | `mvp/app.py` | Plotly scatter with `NCOL` colours and `NRAD` sizes, edges highlighted when in `edges_used`. |
