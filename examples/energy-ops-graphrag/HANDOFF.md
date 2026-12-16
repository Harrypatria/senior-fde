# Handoff: GraphRAG for downstream energy operations

## 3-minute demo

0:00. Open two terminals. In both, `cd examples/energy-ops-graphrag`.

0:20. Terminal 1, Track A (no senior-fde):

```
cd flat-rag
pip install -r requirements.txt
streamlit run app.py
```

Ask: "Which supplier provides crude to downstream refining?"

Point out: three rows returned, no relationship, no path, no provenance.

1:10. Terminal 2, Track B (with senior-fde):

```
cd mvp
pip install -r requirements.txt
streamlit run app.py
```

Same question. Watch: 2 anchors, 19 neighbours, 28 edges used. The provenance
table shows the exact `source -relation-> target` chain. The graph view lights
up only the nodes and edges that produced the answer.

1:50. Switch to "Global (community rollup)". Ask: "Give me a rollup of Aviation Fuels segment".

Point out: segment + products + processes + organizations in one pass.

2:20. Expand "Entity disambiguation". Type `Natural Gas`. Four typed candidates
appear. Flat RAG cannot do this because it has no entity model.

2:50. Close with `VERIFICATION.md` open on the projector. The gate ran before any code.

## Deliverables index

- `DISCOVERY.md`, `RECON.md`, `BRD.md`, `SRD.md`, `PLAN.md`, `ARCHITECTURE.md`
- `uml/use-case.mmd`, `uml/data-model.mmd`, `uml/activity-flow.mmd`
- `data/nodes.csv`, `data/links.csv`
- `flat-rag/app.py` (Track A baseline)
- `mvp/graph_rag.py`, `mvp/app.py` (Track B app)
- `VERIFICATION.md` (runtime proof)
- `STATE.md` (phase ledger)

## Phase-2 hardening checklist

| Area | Phase-1 state | Phase-2 target | Owner gate |
|---|---|---|---|
| Entity extraction | Manual CSV authoring | LLM-assisted extraction with human review | Promote only when inter-annotator agreement >= 0.8 |
| Community detection | Flat segment grouping | Leiden or Louvain on the full graph | Benchmark modularity against the segment baseline |
| Vector search | Sparse TF-IDF | Add a local sentence-transformer for recall | Keep sparse as a fallback and log retrieval source |
| Indonesian language | English-only index | Bilingual index (id / en) | Add alias tables per segment |
| Deployment | Streamlit single process | FastAPI + Streamlit split with auth | SSO + per-segment RBAC before external access |
| Observability | stdout logs | OpenTelemetry traces on every search | 14-day retention before go-live |
| Drift | Static CSVs | Monthly rebuild job driven by SharePoint export | Sign-off by Integrated Planning |
| Red team | None | Jailbreak + hallucination suite | Block release on any high-severity finding |
| Data lineage | File-system paths | `provenance.jsonl` per answer, keyed by query hash | 90-day retention |
| Cost | Zero | Capped per-user daily LLM budget when LLM is added | Hard cap in config |
