# Customer Discovery Brief: Customer & Master Data Quality Resolution

## 1. Customer Context & Why Off-the-Shelf SaaS Failed

- Mid-sized B2B services and distribution company operating in the UK, EU and North America. Customer identity is fragmented across four systems introduced at different times: CRM, BILLING, SUPPORT, and legacy CS spreadsheets exported to CSV.
- Employees routinely find multiple records that may represent the same legal entity but differ by trading name, address, tax identifier or email domain. Name-only or domain-only similarity is not sufficient evidence to merge.
- Prior tooling attempts failed because:
  - Commercial MDM suites required a canonical schema and a trust hierarchy that nobody had signed off on, and they assumed name-equality or domain-equality was enough to merge, which caused confirmed false merges in internal pilots.
  - Spreadsheet-based cleanup had no idempotency, no audit trail, and no protection for sensitive fields (legal name, country, tax identifier, annual value) when two reviewers disagreed.

## 2. Input Surface

- **CRM (`CRM-*`)**: 90 records, richest contact history, sometimes stale legal names.
- **BILLING (`BILL-*`)**: 61 records, authoritative for annual value and billing contact at a point in time.
- **SUPPORT (`SUP-*`)**: 58 records, authoritative for contact email and ticketing ownership.
- **CS_SPREADSHEET (`CS-*`)**: 49 records, informal field edits, high rate of missing identifiers and conflicting trading names.
- **Evaluation artefacts (read-only, never visible to runtime logic)**: `evaluation/pair_labels.csv` (160 gold pair relationships split dev 128 / holdout 32), `evaluation/record_entity_truth.csv` (258 record -> canonical entity map), `evaluation/change_request_labels.csv` (60 change-request gold dispositions, dev 48 / holdout 12).

## 3. Business Pain Translated into Numbers

- Any confirmed false merge on a sensitive field is a reputational and compliance event; the brief declares **zero** holdout false merges as the hard safety ceiling.
- Match precision below 95 percent on recommended auto-links converts into a backlog of manual cleanup work that erases any efficiency gain.
- Every change request that touches legal name, country, tax identifier or annual value must carry current, proposed, source, evidence reference and rationale before an approver can act on it.

## 4. Non-SaaS Technical Edge

Deterministic, pure-Python record linkage with blocking on a domain-root + postcode + country triple, a trigram-set Jaccard name score, and a hard veto on tax-identifier or country conflicts. A rule-driven change-request router that consults `field_source_rules.csv` + evidence type + current vs. proposed delta, and routes any sensitive-field edit into a mandatory approval queue. Full audit trail per pair and per change request. No external calls, no live CRM write, and no destructive merge in the pilot.
