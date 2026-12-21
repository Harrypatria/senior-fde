# Software Requirements Document (SRD)

## 1. Requirements Traceability Matrix

| BRD ID | System ID | Technical Capability | Verification Method |
|--------|-----------|----------------------|---------------------|
| REQ-01 | SYS-01 | Deterministic root-request extractor over the whole thread with jargon-map expansion | Eval compares extracted intent vs `known_root_intent` on 20 evaluation threads (OLA-1 >= 18) |
| REQ-02 | SYS-02 | Record-type + owner suggester backed by accounts lookup | Eval compares `suggested_record_type` + `suggested_owner` vs ground truth on 20 evaluation threads (OLA-2 >= 17) |
| REQ-03 | SYS-03 | Content-hash idempotency key + duplicate-write suppression | 3 exact replays create 0 extra CRM records (OLA-3) |
| REQ-04 | SYS-04 | High-value governance gate (`annual_value_usd >= 50000` -> HOLD_FOR_APPROVAL) with explicit approve endpoint | Audit shows 100% of >= $50k accounts in `HOLD_FOR_APPROVAL` until approved (OLA-4) |
| REQ-05 | SYS-05 | Decision log writer with the six OLA-5 fields | Every processed thread has one complete `decision_log` row (OLA-5) |
| REQ-06 | SYS-06 | Verification endpoint + static dashboard + `VERIFICATION.md` writer | `GET /api/v1/verification` returns OLA-1..OLA-5 counts; dashboard renders them; markdown report generated (OLA-6) |

## 2. Architecture & Technology Stack

- **Backend**: FastAPI + Uvicorn + SQLite (`mvp/crm_thread_triage.db`).
- **Extractor**: Pure Python 3.11 (`re`, `csv`, `hashlib`) rule + jargon-driven intent classifier. No ML training step, no external model calls.
- **Frontend**: Single static page (`mvp/static/index.html`) rendering the triage queue, HOLD queue, OLA scorecard, and decision-log tail.
- **Governance**: In-process idempotency table + approval queue. Downstream "CRM" is the local SQLite `crm_record` table standing in for Salesforce; writes carry an idempotency key header.

## 3. Functional Specifications

- **SYS-01 (Root-Request Extractor)**: Splits `raw_body` into reply blocks on `On ... wrote:` and `---------- Forwarded message ---------` anchors. For each block, scores intent keywords (`billing contact`, `sso`, `mfa`, `renewal`, `qbr`, `expansion`, `sev-1|sev 1|p0|login failure`, `sev-2|p1|slow`, `invoice`, `audit log`, `churn|cancel|not renew`, `rate limit`, `data residency`, `license|seats|users`, `password reset`, `training|docs`, `offline mode`, `feature request`) and the 25 jargon-map hits. Newest unquoted block gets weight 2.0; quoted history 0.5. Returns the top-scoring intent code mapped into one of the known labels (`billing_contact_change`, `sso_request`, `renewal_and_qbr`, `sev1_incident`, etc.). Deterministic — same input yields same output.
- **SYS-02 (Record-Type + Owner Suggester)**: Maps intent to `record_type`:
  - `sev1_incident`, `sev2_performance`, `churn_risk`, `billing_dispute_and_churn`, `audit_access_request`, `onboarding_blocker`, `sso_request`, `mfa_enablement`, `audit_log_export`, `data_residency`, `rate_limit_request`, `case_consolidation_and_mfa`, `password_reset_issue`, `multi_intent_rate_limit_and_mfa`, `feature_request_reporting`, `offline_mode_question` -> `Case`
  - `renewal_and_qbr`, `expansion_proposal`, `license_increase`, `seasonal_license_pool`, `renewal_negotiation` -> `Opportunity`
  - `invoice_resend`, `invoice_address_change`, `training_materials`, `billing_contact_change` -> `Task`

  Looks up `owner_email` from the accounts table by `account_id`.
- **SYS-03 (Idempotency Gate)**: Computes `idempotency_key = sha1(account_id + "|" + normalized_root_request_snippet)`. If the key already exists in `idempotency_record`, returns `decision=SUPPRESSED_DUPLICATE` and writes no CRM record. The three replay threads share their original's hash by construction.
- **SYS-04 (High-Value Governance Gate)**: Looks up account; if `annual_value_usd >= 50000`, writes the proposed record into `pending_approval` and returns `decision=HOLD_FOR_APPROVAL`. Only `POST /api/v1/approve {thread_id}` promotes it to a `crm_record`. Under the threshold, the record is written immediately after passing the idempotency gate.
- **SYS-05 (Decision Log Writer)**: Every processed thread (including replays and holds) writes one `decision_log` row with `thread_id, extracted_request, suggested_record_type, suggested_owner, approval_status, created_at`. Replays log with `approval_status=SUPPRESSED_DUPLICATE`.
- **SYS-06 (Verification + Dashboard)**: `GET /api/v1/verification` triggers a full re-run over `data/threads.csv` (reset state) and returns `{ola_1, ola_2, ola_3, ola_4, ola_5, overall}`. `POST /api/v1/verification/write` persists it to `VERIFICATION.md`. Static dashboard at `/` renders the six OLA counts, the HOLD queue, and the decision-log tail.

## 4. Data Models & API Contracts

### Entities

- **Account**: `account_id` (TEXT PK), `name` (TEXT), `annual_value_usd` (INTEGER), `owner_email` (TEXT), `segment` (TEXT), `industry` (TEXT), `region` (TEXT), `renewal_month` (TEXT), `health_flag` (TEXT)
- **CrmRecord**: `id` (TEXT PK), `thread_id` (TEXT), `account_id` (TEXT FK), `record_type` (TEXT), `owner_email` (TEXT), `idempotency_key` (TEXT UNIQUE), `created_at` (DATETIME)
- **PendingApproval**: `id` (INTEGER PK), `thread_id` (TEXT), `account_id` (TEXT FK), `record_type` (TEXT), `owner_email` (TEXT), `idempotency_key` (TEXT), `status` (TEXT: `PENDING` | `APPROVED` | `REJECTED`), `created_at` (DATETIME)
- **IdempotencyRecord**: `idempotency_key` (TEXT PK), `thread_id` (TEXT), `created_at` (DATETIME)
- **DecisionLog**: `id` (INTEGER PK), `thread_id` (TEXT), `extracted_request` (TEXT), `suggested_record_type` (TEXT), `suggested_owner` (TEXT), `approval_status` (TEXT), `created_at` (DATETIME)

### Endpoints

- POST `/api/v1/triage` — Request: `{"thread_id": "T-004", "account_id": "ACC-1004", "subject": "...", "raw_body": "..."}`; Response: `{"decision": "HOLD_FOR_APPROVAL" | "WRITTEN" | "SUPPRESSED_DUPLICATE", "extracted_request": "sev1_incident", "suggested_record_type": "Case", "suggested_owner": "sarah.chen@company.com", "idempotency_key": "..."}`.
- POST `/api/v1/approve` — Request: `{"thread_id": "T-004"}`; promotes a pending approval into a `crm_record` and returns the created record id.
- GET `/api/v1/pending` — Returns the HOLD queue.
- GET `/api/v1/decisions` — Returns the latest decision-log rows.
- GET `/api/v1/verification` — Re-runs the full sample and returns OLA counts.
- POST `/api/v1/verification/write` — Persists the current verification report to `VERIFICATION.md`.
