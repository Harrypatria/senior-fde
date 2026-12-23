# Business Requirements Document (BRD)

## 1. Business Context

A mid-sized B2B services and distribution company needs a reproducible, audit-safe way to resolve customer master data across CRM, BILLING, SUPPORT and CS spreadsheets. Success is defined by eight numeric Outcome-Level Agreements (OLAs) tied to a labeled evaluation set that the engine never reads at runtime: strict match precision, zero holdout false merges, routed uncertainty, complete change-request evidence, sensitive-field approval, full audit, data-quality visibility, and reproducible handoff.

## 2. Outcome-Level Agreements (OLAs)

| OLA | Threshold | Denominator | How verified |
|-----|-----------|-------------|--------------|
| OLA-01 | Match precision >= 95% on labeled AUTO_MERGE recommendations | pairs recommended AUTO_MERGE with a gold label | REQ-01 + REQ-02, `verify_quality.py --ola=1` |
| OLA-02 | Zero holdout false merges | 32 holdout pairs | REQ-02, `verify_quality.py --ola=2` |
| OLA-03 | 100% of uncertain pairs routed to HUMAN_REVIEW | pairs matching any uncertainty rule (SYS-02) | REQ-03, `verify_quality.py --ola=3` |
| OLA-04 | 100% of change requests carry current + proposed + source + evidence_reference + rationale | all 60 change requests | REQ-04, `verify_quality.py --ola=4` |
| OLA-05 | 100% of sensitive-field change requests held for approval | changes targeting legal_name, country, tax_identifier, annual_value_usd | REQ-05, `verify_quality.py --ola=5` |
| OLA-06 | 100% audit completeness on pairs and change requests | 160 pairs + 60 changes | REQ-06, `verify_quality.py --ola=6` |
| OLA-07 | Missing-and-conflicting field visibility published per source and field | 4 sources x key fields | REQ-07, `verify_quality.py --ola=7` |
| OLA-08 | Written trail present and spec gate passes at COMPLETED | all phase artefacts | REQ-08, `validate_spec.py --target-phase COMPLETED` |

## 3. Stakeholders

- **Data Steward**: owns the merge and change queues, approves sensitive-field edits.
- **Sales Ops Lead**: consumes the OLA scorecard and the data-quality visibility report.
- **Platform Lead**: owns the field-source rules and the eventual production CRM write path (explicitly deferred).

## 4. Requirements

- **REQ-01**: Deterministic candidate-pair scorer producing MERGE_SCORE, VETO_FLAGS, and a recommendation (AUTO_MERGE | HUMAN_REVIEW | NO_MATCH) for every candidate pair, with zero dependency on the gold labels at runtime.
- **REQ-02**: A VETO rule set that blocks AUTO_MERGE whenever the pair has any of: conflicting non-missing `tax_identifier`, conflicting non-missing `country`, or conflicting non-missing `website_domain` roots. Precision target is >= 95% on labeled AUTO_MERGE recommendations and false merges on the 32-pair holdout must equal zero.
- **REQ-03**: An uncertainty rule set routing pairs to HUMAN_REVIEW whenever MERGE_SCORE falls in the ambiguous band or a supporting signal is missing (missing tax id on one side, address conflict within same country, name Jaccard within [0.55, 0.80)).
- **REQ-04**: A change-request pipeline that records current_value, proposed_value, preferred_source (from `field_source_rules.csv`), evidence_type, evidence_reference, and a machine-generated rationale for every one of the 60 requests, with 100% evidence completeness.
- **REQ-05**: Sensitive-field policy: any change targeting `legal_name`, `country`, `tax_identifier`, or `annual_value_usd` is routed to `HOLD_FOR_APPROVAL` and never auto-applied. No destructive merge or record delete.
- **REQ-06**: Append-only audit log capturing one decision per pair and per change request, timestamped and keyed by a content-hash idempotency key so an exact replay of the same input produces zero new audit rows.
- **REQ-07**: Data-quality visibility report: per source system, count of missing values and intra-source conflicts for `tax_identifier`, `website_domain`, `country`, `postcode`, published as JSON on `/api/v1/dq-visibility` and rendered on the dashboard.
- **REQ-08**: Complete written trail (DISCOVERY -> HANDOFF) and spec gate exit 0 at `--target-phase COMPLETED`.

## 5. Explicit Non-Goals

Live CRM / billing write, destructive merge or record delete, live legal registry lookup, customer-facing communications, retraining a classifier, claims about production error rates or time savings.
