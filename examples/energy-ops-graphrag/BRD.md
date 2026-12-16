# Business Requirements Document: GraphRAG for downstream energy ops

## Executive summary

Deliver a retrieval system that answers multi-hop operational questions
across ten downstream energy segments. Current flat-retrieval chatbots
return rows; the business needs chained answers that respect the
segment-process-product-system-counterparty ontology. Success: on five
pre-agreed benchmark questions, every answer must cite the entities and
edges used and must be verifiable against the CSV source.

## Stakeholders

- **Integrated Planning lead**: owns the cross-segment view today via
  spreadsheets; needs the tool to replace that.
- **Segment analysts**: product, process, and systems leads in each of the
  ten segments.
- **Risk committee**: consumes ERM rollups weekly.
- **IT/Data governance**: enforces the local-first, no-external-API
  constraint.

## Numbered requirements

- **REQ-01 Multi-hop traversal.** The system shall answer queries requiring
  one, two, and three-hop traversals across the ontology, including supplier
  -> segment -> process -> product chains.
- **REQ-02 Entity disambiguation.** Where a label collides across types
  (for example "Natural Gas" is both a segment and a product), the system
  shall surface both candidates with type and segment labels.
- **REQ-03 Community rollup.** The system shall return a community (segment)
  summary that aggregates its member nodes and their roles, suitable for
  the monthly Integrated Planning meeting.
- **REQ-04 Provenance.** Every answer shall list the exact node ids and edge
  labels used, so an analyst can audit the chain against `data/nodes.csv`
  and `data/links.csv`.
- **REQ-05 Local-first retrieval.** The system shall run on a laptop without
  external API calls, cloud LLMs, or Ollama. Only CPU-local libraries
  (`networkx`, `scikit-learn`, `streamlit`) are permitted.

## Risks

- **Data drift**: the CSVs are a static snapshot. Mitigation: ingestion
  is a pure function of the CSVs; swapping files is enough to refresh.
- **Hallucinated chains**: summarisation might invent edges. Mitigation:
  template summarisation only, with REQ-04 provenance mandatory.
- **Scale**: 50 nodes is small, but the design must survive 10x. Mitigation:
  precompute community cache at load time, not per query.
