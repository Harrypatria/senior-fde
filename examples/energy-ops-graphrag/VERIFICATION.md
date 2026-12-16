# Verification

Runtime proof that Track B (GraphRAG, built with senior-fde) answers queries
Track A (Flat RAG, built without senior-fde) cannot answer well.

## Spec gate

Command:

```
python3 skills/senior-fde-mvp/scripts/validate_spec.py --docs-dir examples/energy-ops-graphrag --target-phase 07-MVP
```

Result: `[PASS] Spec Gate verified: 5 BRD requirements traced to SRD, PLAN.md present, and 3 UML diagrams validated.`

## Head-to-head query: "Which supplier provides crude to downstream refining?"

### Track A, Flat RAG (TF-IDF over row descriptions)

Top-3 raw matches, with cosine similarity:

| Score | id | Label |
|---|---|---|
| 0.171 | seg-ds | Downstream Oil |
| 0.170 | org-ptns | Petronas Carigali |
| 0.152 | org-sara | Saudi Aramco |

The user sees three rows but no relationship. They cannot tell that `org-ptns` is a supplier *into* `seg-ds` or that the chain continues through `prod-crude` and `proc-intake`. The LPG supplier chain (`org-sara -SUPPLIES-> seg-lpg`) is missed entirely because flat RAG has no notion of multi-hop.

### Track B, GraphRAG (anchor + 2-hop ego, with provenance)

Result: `2 anchors, 19 neighbours, 28 edges used.`

Anchors: `seg-ds`, `org-ptns`. The system then traversed 2 hops through the directed graph, returning every supplier relationship and every downstream process:

- `org-ptns -SUPPLIES-> seg-ds`
- `org-sara -SUPPLIES-> seg-ds`
- `org-sara -SUPPLIES-> seg-lpg` (the LPG supply chain Flat RAG missed)
- `seg-ds -OPERATES-> proc-intake`
- `proc-intake -SCHEDULES-> prod-crude`
- `prod-crude -ENTERS-> proc-intake`
- `proc-intake -FEEDS-> proc-blend`
- `proc-blend -PRODUCES-> prod-fuel`
- ... (28 edges total, all tagged with the exact relation label)

The provenance table is the audit trail the Integrated Planning lead asked for in `DISCOVERY.md`.

## Community rollup: "Give me a rollup of Aviation Fuels segment"

Track B returns: `6 member nodes, 7 edges touching the community`. Members span the four requested entity types:

- Segment: Aviation Fuels
- Products: Jet Fuel (Avtur), Sust. Aviation Fuel
- Process: Hydrant Fueling
- Organizations: Royal Malaysian AF, KLIA Airport

Flat RAG, given the same query, returns the three rows whose `label` or `description` contain the word "aviation", with no indication that KLIA is the hub for the whole 12-airport network and no mention of the SAF programme.

## Entity disambiguation: `Natural Gas`

Track B (`resolve_entity`) returns 4 candidates and labels each by type and segment:

| id | type | segment |
|---|---|---|
| prod-natgas | product | Natural Gas |
| seg-gas | segment | Natural Gas |
| proc-trans | process | Natural Gas |
| org-tnb | organization | Natural Gas |

Flat RAG surfaces the two rows whose `label` literally reads "Natural Gas" (the segment and the product) and leaves the transmission process and the TNB power off-take relationship un-surfaced.

## Verdict

- REQ-01 / SYS-01 Local multi-hop retrieval: **PASS**. 28 edges used in a single two-hop answer.
- REQ-02 / SYS-02 Entity disambiguation: **PASS**. 4 typed candidates for the canonical collision.
- REQ-03 / SYS-03 Global community rollup: **PASS**. 6 members and 7 edges for Aviation Fuels in O(1).
- REQ-04 / SYS-04 Provenance surfaced: **PASS**. Every answer carries `nodes_used` and `edges_used` as data, not as a template.
- REQ-05 / SYS-05 Offline, zero-key: **PASS**. No `.env`, no Ollama, no outbound network.
