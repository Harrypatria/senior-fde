# Business Requirements Document (BRD)

## 1. Executive Summary & Problem Statement

Sales and Customer Success at a mid-size B2B software company (180 people, 25 active accounts, $12k-$320k ACV) triage customer email threads by hand. Real requests sit 3-6 replies deep, internal shortcuts (CSAT, P0, QBR, SSO, SEV-1) are everywhere, retry loops create duplicate CRM records, and accounts worth $50k+ get silent automated writes with no human in the loop. Two commercial classifiers already failed this bar. This deployment delivers a small governed triage service whose acceptance is defined by six measurable **Outcome-Level Agreements (OLAs)** counted on the customer's own 25-thread labeled sample plus 3 exact replays.

## 2. Business Goals & Success Metrics (OLA acceptance gate)

| OLA | Scope | Baseline | Target (MVP) | Measurement |
|-----|-------|----------|--------------|-------------|
| OLA-1 | Root-request extraction | demo-tier, uneven on real threads | >= 18 of 20 evaluation threads correct (90%) | Compare extracted intent vs `known_root_intent` |
| OLA-2 | Record type & owner suggestion | wrong queue frequent | >= 17 of 20 judged useful (85%) | Compare suggested `record_type` + `owner_email` vs ground truth |
| OLA-3 | Duplicate prevention under replay | 6-10 duplicates per outage | 0 extra records on 3 exact replays | Idempotency key dedup log |
| OLA-4 | High-value account protection | silent automated writes | 100% of accounts with `annual_value_usd >= 50000` held for approval | Decision log review |
| OLA-5 | Decision log completeness | missing fields / no trail | Every processed thread logs `thread_id, extracted_request, suggested_record_type, suggested_owner, approval_status, timestamp` | Row-level audit |
| OLA-6 | Spec & handoff readiness | tribal knowledge | Full written trail (DISCOVERY -> HANDOFF) + passing spec gate | `validate_spec.py --target-phase COMPLETED` exits 0 |

## 3. User Roles & Personas

- **Inbound Email Relay (External Actor)**: Posts whole thread bodies (`raw_body` + headers) to the triage service.
- **Triage Operator (Ops Admin)**: Reviews the queue of `HOLD_FOR_APPROVAL` items for high-value accounts, approves or rejects, and sees decisions appear in the audit log.
- **Sales Ops Lead (Reviewer)**: Reads the weekly OLA scorecard produced by the verification endpoint.
- **CRM Record Store (Downstream System)**: Receives governed writes (idempotency-keyed) only after approval or when the account is below the $50k threshold.

## 4. Scope Matrix

### In-Scope (MVP Phase 1)

- **REQ-01**: Deterministic root-request extractor that reads the full thread body, expands the 25-entry jargon map, and emits an intent label whose accuracy on the evaluation 20 is **>= 18/20** (OLA-1).
- **REQ-02**: Record-type + owner suggester that reaches the owner from the accounts table and the record type from intent evidence, hitting **>= 17/20** judged-useful on the evaluation 20 (OLA-2).
- **REQ-03**: Content-hash idempotency key that reduces the three exact replays to **0 additional CRM records** (OLA-3).
- **REQ-04**: Governance gate that forces `HOLD_FOR_APPROVAL` for any account with `annual_value_usd >= 50000` and never writes a CRM record for one without an explicit `POST /api/v1/approve` (OLA-4).
- **REQ-05**: Decision-log writer that persists one complete row per processed thread (including replays and holds) with the six OLA-5 fields (OLA-5).
- **REQ-06**: Verification endpoint `GET /api/v1/verification` that re-runs the entire sample and returns OLA-1..OLA-5 counts in one JSON payload plus a persisted `VERIFICATION.md` (OLA-6).

### Out-of-Scope (Explicitly Deferred)

- Live production CRM credentials / real Salesforce write path.
- Non-English threads, attachments, voice notes.
- Automatic ticket closure or SLA replies back to the customer.
- Training a new model from scratch; the extractor is rule + jargon-driven on purpose.

## 5. Assumptions & Operational Risks

- **Assumption**: Account master data (`accounts.csv`) is fresh at service boot; `owner_email` and `annual_value_usd` are authoritative.
- **Risk & Mitigation**: A forwarded thread could carry an old quoted request that is no longer the real ask; mitigated by weighting the newest unquoted block plus explicit jargon hits over quoted history.
- **Risk & Mitigation**: An operator could re-submit an approved thread via the retry button; mitigated by the content-hash idempotency key (REQ-03) which rejects a second write with the same hash.
