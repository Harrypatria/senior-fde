# Energy Ops · GraphRAG

Retrieval over 50 entities and 66 edges of downstream energy operations: refinery units, feedstocks, maintenance events, outages, assays, and shift leads. Same corpus, two agents, so the uplift is attributable.

---

## Without senior-fde

Flat TF-IDF baseline. A naive solution typically:

- Fetches the top-k passages for a query and answers from them, with no notion of the graph structure that connects a crude assay to the unit that processed it and to the outage that followed.
- Cannot cite multi-hop reasoning, so the shift lead's "why did yield drop" question comes back with the three most similar paragraphs, not the chain of causes.
- Has no provenance view: the user cannot tell which edge supplied which fact.

---

## With senior-fde

Full phase ladder gated by `validate_spec.py`. Same corpus as the baseline, graph structure added.

**Engine**
- 50-entity / 66-edge knowledge graph with typed relations
- Multi-hop neighbour expansion, relation-tagged edges
- Provenance view that traces each claim back to a node and an edge
- Side-by-side Streamlit app running flat-RAG and GraphRAG on the same question

**Runtime evidence**: see [VERIFICATION.md](VERIFICATION.md) and the flat-RAG vs GraphRAG screenshots in `assets/`.

---

## Screenshots

![GraphRAG answer with senior-fde](../../assets/graph_rag_with_fde.png)

![Flat-RAG baseline](../../assets/rag_without_fde.png)

---

## Run it

```bash
pip install -r mvp/requirements.txt

# baseline flat-RAG
streamlit run flat-rag/app.py --server.port 8511

# graph-augmented
streamlit run mvp/app.py --server.port 8512
```

---

## Deliverables

[STATE](STATE.md) · [DISCOVERY](DISCOVERY.md) · [RECON](RECON.md) · [BRD](BRD.md) · [SRD](SRD.md) · [UML](uml/) · [PLAN](PLAN.md) · [VERIFICATION](VERIFICATION.md) · [HANDOFF](HANDOFF.md)
