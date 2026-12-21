# Atomic Wave Implementation Plan

## Wave 1: Data Load, Jargon Map & Root-Request Extractor

- **TASK-01 (SYS-01)**: Implement deterministic rule + jargon-driven extractor (`mvp/extractor.py`) that splits threads into reply blocks, weights the newest unquoted block 2.0 / quoted history 0.5, and maps evidence into the known intent labels. Zero external model calls.
  - Acceptance Command: `python -c "from mvp.extractor import extract; print(extract('billing contact change please'))"`
- **TASK-02 (SYS-02)**: Initialize SQLite store (`mvp/db.py`) and seed the 25 accounts, 25 jargon rows, and 28 threads from `data/*.csv`. Build the intent -> record-type mapping table in code.
  - Acceptance Command: `python -c "import mvp.db as db; db.init_db(); print('CRM_DB_OK', len(db.list_accounts()))"`

## Wave 2: Governance Gate, Idempotency, Decision Log & Triage API

- **TASK-03 (SYS-03, SYS-04, SYS-05)**: Implement `POST /api/v1/triage` with content-hash idempotency gate (`sha1(account_id + normalized_root_snippet)`), `annual_value_usd >= 50000` HOLD_FOR_APPROVAL branch, `POST /api/v1/approve`, and the decision-log writer that persists one complete row per processed thread.
  - Acceptance Command: `curl -s http://127.0.0.1:8300/api/v1/pending`

## Wave 3: Verification Endpoint, OLA Scorecard & Dashboard

- **TASK-04 (SYS-06)**: Build `GET /api/v1/verification` that resets state, re-runs all 28 threads, and returns OLA-1..OLA-5 counts. Add `POST /api/v1/verification/write` that persists the result to `VERIFICATION.md`. Ship the static dashboard (`mvp/static/index.html`) that renders the six OLA counts, the HOLD queue, and the decision-log tail.
  - Acceptance Command: `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8300/`

## Wave 4: Verification Harness

- **TASK-05 (verify script)**: Ship `scripts/verify_ola.py` that boots the service in-process via `TestClient`, posts the 28 threads, approves every pending high-value record, calls `GET /api/v1/verification`, and writes the `[PASS]`/`[FAIL]` rows for OLA-1..OLA-5 into `VERIFICATION.md`.
  - Acceptance Command: `python scripts/verify_ola.py`
