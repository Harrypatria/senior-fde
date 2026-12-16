# Discovery brief: GraphRAG for downstream energy operations

## 1. Customer context

Integrated downstream energy group: three coastal refineries, a national gas
transmission network, LPG bottling, lubricants, a retail station footprint, a
petrochemical cracker, aviation and marine fuels, and a commercial trading
desk. Analysts across those segments routinely ask cross-segment questions
that no single system can answer. A monthly Integrated Planning meeting
already coordinates nine segments; the analysts want the same stitched view
on demand.

## 2. Pain, as stated

- "I can find a row about SCADA. I cannot find out what SCADA protects, which
  supplier's risk register that depends on, or which product line is exposed
  if the pipeline fails."
- "Natural Gas appears in three places: a segment, a product, and a TNB
  power contract. Our chatbot pastes all three and leaves the operator to
  reconcile them."
- "The Integrated Planning team keeps a spreadsheet of who-coordinates-what.
  Nobody outside that team can read it."

## 3. Gap questions asked (<= 5)

1. What are the five hardest questions the current tool fails on? Answer
   gathered: supplier to product trace, cross-segment impact, segment rollup,
   feedstock chain, certification scope.
2. Which systems are authoritative for the entity ontology? Answer: ERM
   register (segments), SAP (products/processes), SCADA (physical systems),
   PRM (counterparties).
3. Is there a central knowledge graph or is this greenfield? Answer: no
   central graph. Entity and relationship data exist as flat exports.
4. Does the customer want a chatbot or a graph-aware analyst tool? Answer:
   graph-aware tool first, chatbot later. Correctness over conversation.
5. What are the hard constraints? Answer: local-first, no cloud LLM, no
   OpenAI keys, and reviewable retrieval provenance for audit.

## 4. Scope the FDE will own

- Ingest the ontology from CSV (nodes and relationships).
- Build a traversable graph with entity-type and segment-community metadata.
- Answer local questions (anchor + one or two hops).
- Answer global questions (summarise by community).
- Make every answer provenance-traceable: which rows, which edges, which hops.

## 5. Out of scope for this MVP

- Generative text summarisation via a hosted LLM.
- Writing back into source systems (SAP, SCADA, ERM).
- Incremental graph updates. The dataset is static in this cut.
