# Software Requirements Document (SRD)

## 1. Requirement -> System Traceability

| REQ | SYS | Contract | Acceptance signal |
|-----|-----|----------|-------------------|
| REQ-01 | SYS-01 | Deterministic pair scorer (name Jaccard + domain-root + postcode + country) | `POST /api/v1/linkage/run` populates `pair_decision` for all 160 pairs |
| REQ-02 | SYS-02 | Hard-veto rule set on tax_id / country / domain conflicts | `GET /api/v1/verification` reports OLA-01 PASS + OLA-02 PASS |
| REQ-03 | SYS-03 | Uncertainty router to HUMAN_REVIEW | Every pair matching an uncertainty rule has `recommendation=HUMAN_REVIEW` |
| REQ-04 | SYS-04 | Change-request pipeline with field-source rationale | Every row in `change_decision` has non-null current, proposed, source, evidence_reference, rationale |
| REQ-05 | SYS-05 | Sensitive-field approval queue (legal_name / country / tax_identifier / annual_value_usd) | `GET /api/v1/approvals` lists every sensitive-field change; none applied without `POST /api/v1/change/approve` |
| REQ-06 | SYS-06 | Append-only audit log, content-hash idempotency | Replay-run of identical candidate_pairs produces zero new audit rows |
| REQ-07 | SYS-07 | Data-quality visibility report | `GET /api/v1/dq-visibility` returns counts by source x field |
| REQ-08 | SYS-08 | Phase-complete spec gate | `validate_spec.py --target-phase COMPLETED` exits 0 |

## 2. Architecture

- **Backend**: FastAPI + Uvicorn + SQLite (`mvp/cmdq.db`) with WAL journaling.
- **Compute**: Pure-Python deterministic linkage engine and change-request router. No scikit-learn, no external match-service call, no live registry call. Zero use of `evaluation/*` at runtime.
- **Frontend**: Static single-page dashboard served from `mvp/static/index.html`; monochrome token layer consistent with the other FDE showcases.
- **Harness**: `scripts/verify_quality.py` boots the app via FastAPI `TestClient`, runs the linkage and change pipelines, scores decisions against gold labels, and writes `VERIFICATION.md` with eight runtime `[PASS]` rows.

## 3. System Contracts

- **SYS-01 (Pair scorer)**: `POST /api/v1/linkage/run` reloads source records and candidate pairs, and for each pair computes:
  - `name_jaccard`: trigram-set Jaccard on normalised (customer_name + trading_name).
  - `domain_match`: 1 if both domains present and their roots equal, -1 if both present and roots differ, 0 otherwise.
  - `tax_id_match`: 1 if both present and equal, -1 if both present and differ, 0 if either missing.
  - `country_match`: 1 if both present and equal, -1 if both present and differ, 0 otherwise.
  - `postcode_match`: 1 if both present and equal, 0 otherwise.
  - `merge_score = name_jaccard + 0.4*domain_match + 0.6*tax_id_match + 0.3*country_match + 0.2*postcode_match`
- **SYS-02 (Veto)**: recommendation is `NO_MATCH` if any of `tax_id_match=-1`, `country_match=-1`, `domain_match=-1`; else `AUTO_MERGE` if `merge_score >= 1.3`; else `HUMAN_REVIEW` if `merge_score >= 0.55`; else `NO_MATCH`. The veto overrides score. Target precision on labeled AUTO_MERGE pairs is >= 95% and holdout false merges = 0.
- **SYS-03 (Uncertainty router)**: forces `HUMAN_REVIEW` when `name_jaccard in [0.55, 0.80)` AND not vetoed AND no supporting hard-identifier match (tax_id or domain) is positive.
- **SYS-04 (Change router)**: for each change request, resolves preferred source from `field_source_rules.csv`, writes `current_value`, `proposed_value`, `source`, `evidence_reference`, and a rationale string composed from (evidence_type, request_channel, field rule). Any change with `evidence_type in ("informal_email", "cleanup_batch")` and no supporting portal/contract evidence is classified `INSUFFICIENT_EVIDENCE`.
- **SYS-05 (Sensitive-field policy)**: any change on `legal_name`, `country`, `tax_identifier`, `annual_value_usd` gets `HOLD_FOR_APPROVAL` regardless of evidence strength. Non-sensitive changes with strong evidence get `ELIGIBLE_FOR_CONTROLLED_UPDATE`. Approvals move the decision to `APPROVED_FOR_UPDATE` and never mutate the source record in place; the proposed value is recorded as the next golden-record candidate.
- **SYS-06 (Audit / idempotency)**: idempotency key = `sha1(pair_id + record_a_id + record_b_id)` for pairs, `sha1(change_request_id + requested_field + current_value + proposed_value)` for changes. Re-run of `/api/v1/linkage/run` and `/api/v1/changes/run` produces zero new audit rows when inputs are unchanged.
- **SYS-07 (DQ visibility)**: `/api/v1/dq-visibility` returns `{source: {field: {missing_count, conflict_count, total}}}` across `tax_identifier`, `website_domain`, `country`, `postcode`.
- **SYS-08 (Spec gate)**: deterministic REQ->SYS traceability + UML + PLAN check via `validate_spec.py --target-phase COMPLETED`.

## 4. HTTP Surface

- `GET /` — dashboard.
- `GET /health` — liveness + counts.
- `POST /api/v1/linkage/run` — run SYS-01..SYS-03 over all candidate pairs.
- `POST /api/v1/changes/run` — run SYS-04..SYS-05 over all change requests.
- `GET /api/v1/pairs` — pair decisions with score breakdown and veto flags.
- `GET /api/v1/changes` — change-request decisions.
- `GET /api/v1/approvals` — approval queue (sensitive-field holds).
- `POST /api/v1/change/approve` — body `{change_request_id}`.
- `GET /api/v1/dq-visibility` — missing / conflict counts per source x field.
- `GET /api/v1/verification` — live OLA scorecard (reads gold labels).
- `POST /api/v1/verification/write` — persist `VERIFICATION.md`.
