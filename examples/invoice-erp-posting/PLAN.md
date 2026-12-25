# Plan · Invoice Capture Pipeline

## Policy constants
`TOLERANCE = 0.05`, `HIGH_VALUE_THRESHOLD = 10_000.00`,
external ceiling **30 req / min**, worker self-limit **20 req / min**.

## Wave 1 — Data model and ingest
- W1.1 Create SQLite schema: suppliers, purchase_orders, invoices, invoice_lines,
  extractions, erp_postings, audit_log. UNIQUE on `(supplier_id, invoice_number)`
  for erp_postings.
- W1.2 Loader: import the four CSVs from `data/` into SQLite.

## Wave 2 — Core engine modules
- W2.1 `extractor.py` — SYS-01 confidence tiering from layout_notes + completeness.
- W2.2 `arithmetic.py` — SYS-02 lines + tax vs stated_total with TOLERANCE.
- W2.3 `pomatch.py` — SYS-03 PO lookup and match status.
- W2.4 `router.py` — SYS-04 review-router rule.

## Wave 3 — Posting and audit
- W3.1 `erp.py` — SYS-05 idempotent ERP write (INSERT OR IGNORE on UNIQUE key).
- W3.2 `audit.py` — SYS-06 single audit row per invoice; same transaction.
- W3.3 Rate-limit stub respecting the worker self-limit (20 req / min).

## Wave 4 — API and viewer
- W4.1 FastAPI `main.py` exposing /ingest, /extract, /validate, /post,
  /approve, /scorecard.
- W4.2 Static `static/index.html` dashboard.
- W4.3 Streamlit `app.py` four-tab viewer reusing the engine modules.

## Wave 5 — Verification
- W5.1 `scripts/verify_pipeline.py` in-process TestClient harness driving SYS-07.
- W5.2 SYS-07 verification reporter: read SQLite state, score OLA-1..OLA-6,
  write `VERIFICATION.md` with [PASS] / [FAIL] rows.

## Wave 6 — Handoff
- W6.1 `HANDOFF.md` with runbook + rollback.
- W6.2 Advance STATE.md to COMPLETED only after
  `validate_spec.py --target-phase COMPLETED` exits 0.
