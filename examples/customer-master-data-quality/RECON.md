# Semantic Ontology & Data-Quality Reconnaissance

## 1. Entity Hierarchy & Identity Keys

- **Unified Hierarchy**: SourceSystem (CRM | BILLING | SUPPORT | CS_SPREADSHEET) -> SourceRecord (`source_record_id`) -> CandidatePair (`pair_id`) -> ChangeRequest (`change_request_id`) -> ProposedCluster -> ApprovedGoldenRecord.
- **Identity signals, from strongest to weakest**: `tax_identifier` (unique synthetic ID; conflict = hard veto on auto-merge), `website_domain` root + `country` combo, `postcode` + `country`, trigram-set Jaccard on normalized `customer_name` vs `trading_name`, `contact_email` local-part + domain root. `annual_value_usd` is **not** an identity feature.
- **Normalisation rules used by the engine (deterministic, reproducible)**:
  - Name: lowercase, strip punctuation, drop legal-form tokens (`ltd`, `limited`, `llc`, `inc`, `gmbh`, `plc`, `corp`), collapse whitespace, replace `&` with `and`, concat `customer_name` + `trading_name` when both exist.
  - Domain: strip `www.`, keep up to the public suffix root (`.example` / `.example.test` treated as a TLD here because the synthetic set uses reserved domains).
  - Postcode: uppercase, strip whitespace.
  - Country: uppercase, drop punctuation.

## 2. Field-Source Trust Rules (from `data/field_source_rules.csv`)

| Field | Preferred source | Fallback | Rule used by SYS-04 |
|-------|------------------|----------|---------------------|
| legal_name | company registry / signed contract | CRM | Never overwrite from informal email or spreadsheet alone |
| website_domain | verified website / registry | CRM | Shared parent domain alone is not enough to merge |
| billing_email | billing portal / confirmed customer request | BILLING | Sender address is not confirmation |
| phone | signed contract / confirmed request | CRM | Supporting evidence only, never a unique identifier |
| address | registry / signed contract | BILLING | Different sites may belong to one organisation |
| country | registry / signed contract | CRM | Country conflict blocks auto-merge |
| tax_identifier | registry / signed contract | BILLING | Conflicting identifiers block auto-merge |
| annual_value_usd | BILLING | CRM | Commercial values are time-dependent; retain effective date and source |

## 3. Environment & Data-Quality Quirks

- `postcode` is missing on ~18% of CRM records and ~55% of CS_SPREADSHEET records; blocking must tolerate a missing postcode without silently expanding the candidate space.
- `tax_identifier` is missing on ~30% of records; missing is treated as unknown, not as confirmation of identity in either direction.
- `trading_name` is a noisy surface form; the match engine concats it with `customer_name` for the Jaccard score but never treats it as a primary key.
- `annual_value_usd` is **time-dependent**; every proposed change to this field must retain the source and `updated_at` to avoid overwriting a newer billing figure with an older one from CRM.
- Reserved synthetic domains (`*.example`, `*.example.test`) — the engine treats them as opaque strings and does not attempt live DNS or registry checks.

## 4. Gold Label Segregation

Runtime code in `mvp/` NEVER reads anything under `evaluation/`. The verification harness in `scripts/verify_quality.py` is the only module permitted to load gold labels, and only to score the engine's decisions; it does not feed them back in.
