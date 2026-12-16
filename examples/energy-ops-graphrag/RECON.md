# Recon: environment and data ontology

## 1. Data assets probed

- `data/nodes.csv`. 50 rows. Columns: `id`, `label`, `type`, `segment`,
  `color`, `radius`, `description`.
- `data/links.csv`. 66 rows. Columns: `source`, `target`, `label`.

## 2. Entity-type ontology

| Type | Count | Visual class | Radius | Example |
|------|-------|--------------|--------|---------|
| `segment` | 10 | `#c0392b` | 14 | `seg-ds` Downstream Oil |
| `product` | 12 | `#d4680a` | 11 | `prod-crude` Crude Oil |
| `process` | 12 | `#1a6aaa` | 10 | `proc-crack` Steam Cracking |
| `system` | 8 | `#1a7a4a` | 9 | `sys-scada` SCADA |
| `organization` | 8 | `#7d3c98` | 12 | `org-sara` Saudi Aramco |

## 3. Relationship ontology

Edge labels observed, grouped by direction of causality:

- Operational ownership: `OPERATES`, `MANAGES`, `CONDUCTS`.
- Transformation: `PROCESSES`, `PRODUCES`, `BLENDS`, `FORMULATES`,
  `FILLS`, `LOADS`, `SCHEDULES`.
- Flow: `FEEDS`, `FEEDSTOCK`, `ENTERS`, `SUPPLIES`, `DELIVERS`, `EXPORTS`,
  `TRANSMITS`, `DISTRIBUTES`, `RETAILS`.
- Governance: `CERTIFIES`, `ENABLES`, `COORDINATES`.
- Instrumentation: `MONITORS`, `TRACKS`, `CONTROLS`, `MEASURES`, `EXECUTES`,
  `AUTOMATES`, `SUPPORTS`.
- Service relationship: `SERVES`, `FUELS`, `POWERS`, `OPERATES_AT`.

## 4. Graph properties (precomputed)

- Directed, acyclic across process-product flow; cyclic only through
  `seg-int` (Integrated Planning) which fan-outs to every operational
  segment via `COORDINATES`.
- Communities align with the `segment` field. Ten natural communities
  (one per segment value). `seg-int` is a bridge node, not its own
  community.
- Longest useful chain observed: `org-sara` -> `seg-ds` -> `proc-intake`
  -> `prod-crude` -> `proc-blend` -> `prod-fuel`. Five hops. The flat
  baseline cannot follow this.

## 5. Integration constraints

- No external API. No OpenAI, no Ollama. Retrieval must be CPU-only.
- Library choice: `networkx` for graph operations, `scikit-learn` for
  TF-IDF on descriptions. The published `graphrag` package from PyPI
  inspires the architecture (local + global search) but is not imported
  because it requires an LLM endpoint.
- Visualisation: Streamlit + pyvis / plotly. Must respect `NCOL` and
  `NRAD` from source so the graph matches the upstream JS renderer.
