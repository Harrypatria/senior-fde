# Energy Ops · GraphRAG

A paired A/B showcase comparing traditional **Flat RAG** against **GraphRAG** over the same downstream energy operations knowledge base. Track A is a baseline built with no methodology. Track B rides the full `senior-fde` pipeline, so every answer carries nodes-and-edges provenance and the spec gate blocked code until the specification was traceable.

## What is inside

| Track   | Folder                     | Retrieval          | Methodology              | Provenance                       |
|---------|----------------------------|--------------------|--------------------------|----------------------------------|
| A       | [`flat-rag/`](flat-rag/)   | TF-IDF, single hop | None                     | Top-k row scores only            |
| B (FDE) | [`mvp/`](mvp/)             | Ego-graph + global rollup | `senior-fde` (`docs/*`)  | Nodes + edges used, per answer   |

Same 50-node, 66-link graph in [`data/`](data/). Same questions. Different answers. Track B tells you exactly which facts it used.

## Quickstart

### Track A · Flat RAG baseline

```bash
cd examples/energy-ops-graphrag/flat-rag
pip install -r requirements.txt
streamlit run app.py
```

### Track B · GraphRAG with the FDE pipeline

```bash
cd examples/energy-ops-graphrag/mvp
pip install -r requirements.txt
streamlit run app.py
```

Both apps open on `http://localhost:8501`. Streamlit will pick a different port if 8501 is busy and print it to the terminal.

> Windows users: `streamlit` is already a plain command, no `PYTHONPATH=` prefix needed.

## What you will see in Track B

- **Chat interface** modelled on Claude.ai and ChatGPT. Ask a question, read the answer, inspect the provenance.
- **Interactive knowledge graph** on the right, with nodes colored by type:
  - `segment` (stone), `product` (blue), `process` (amber), `system` (violet), `organization` (emerald).
- **Mode switch** between *Local* (anchor plus two hops) and *Global* (community rollup across segments).
- **Entity disambiguation** and **community rollups**, each wired to a `SYS-XX` requirement in [`SRD.md`](SRD.md).

## Why the FDE pipeline matters here

The `senior-fde` spec gate refused to let code land until:

1. The `BRD.md` named the four user goals in plain language, each tagged `REQ-01`..`REQ-04`.
2. Every `REQ-XX` was traced to one or more `SYS-XX` entries in `SRD.md`.
3. Three Mermaid diagrams in [`uml/`](uml/) captured use-case, data model, and activity flow.
4. `PLAN.md` decomposed the work into atomic waves.
5. `VERIFICATION.md` carried `[PASS]` rows for the retrieval acceptance tests.

Try running the gate yourself:

```bash
python ../../skills/senior-fde-mvp/scripts/validate_spec.py --target-phase 09-HANDOFF --docs-dir .
```

## Documents

- [`DISCOVERY.md`](DISCOVERY.md) — the user interviews that seeded the design
- [`RECON.md`](RECON.md) — the ontology and data environment
- [`BRD.md`](BRD.md) — business requirements with `REQ-XX`
- [`SRD.md`](SRD.md) — system requirements with `SYS-XX` and REQ traceability
- [`ARCHITECTURE.md`](ARCHITECTURE.md) — the Flat RAG vs. GraphRAG decision log
- [`PLAN.md`](PLAN.md) — atomic wave plan
- [`uml/`](uml/) — three Mermaid diagrams
- [`VERIFICATION.md`](VERIFICATION.md) — runtime evidence
- [`HANDOFF.md`](HANDOFF.md) — three-minute demo script and Phase-2 roadmap

## Data

- [`data/nodes.csv`](data/nodes.csv) — 50 typed nodes (segment, product, process, system, organization)
- [`data/links.csv`](data/links.csv) — 66 typed relations (`supplies`, `consumes`, `produces`, `operates`, ...)

Both CSVs are hand-curated snapshots representative of a mid-size Asia-Pacific downstream operator. No real customer data.

## Tutorials

- [English tutorial](../../tutorial.en.md#energy-ops-graphrag)
- [Bahasa Indonesia](../../tutorial.id.md#energy-ops-graphrag)
