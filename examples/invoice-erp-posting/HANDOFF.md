# Handoff · Invoice ERP Posting

## What this is
A governed capture pipeline for supplier invoices. Extracts core fields,
checks arithmetic, matches to POs, holds risky items, writes idempotently
to a simulated ERP, and emits a scorecard against six OLAs.

## Repository layout
```
examples/invoice-erp-posting/
├── DISCOVERY.md RECON.md BRD.md SRD.md PLAN.md VERIFICATION.md HANDOFF.md STATE.md
├── uml/                   use-case · data-model · activity-flow
├── data/                  suppliers · POs · invoices (+ 3 replays) · lines
├── mvp/
│   ├── db.py              SQLite schema + CSV loader
│   ├── engine.py          SYS-01..SYS-04 (same module used by API + Streamlit + harness)
│   ├── posting.py         SYS-05 idempotent write + SYS-06 audit
│   ├── main.py            FastAPI (ingest · extract · validate · post · approve · scorecard)
│   ├── app.py             Streamlit four-tab viewer
│   ├── static/index.html  Minimal HTML dashboard
│   └── requirements.txt
└── scripts/verify_pipeline.py   In-process TestClient harness
```

## Runbook

### Run the API
```
cd examples/invoice-erp-posting/mvp
pip install -r requirements.txt
uvicorn mvp.main:app --app-dir .. --port 8530
# open http://127.0.0.1:8530/
```
Click Ingest → Extract → Validate → Post. OLA scorecard appears.

### Run the Streamlit viewer
```
cd examples/invoice-erp-posting/mvp
streamlit run app.py --server.port 8531
```

### Re-run verification
```
cd examples/invoice-erp-posting
python scripts/verify_pipeline.py
```
Writes `VERIFICATION.md` with [PASS] / [FAIL] rows.

### Validate specs and phase gate
```
python ../../skills/senior-fde-mvp/scripts/validate_spec.py \
  --docs-dir . --target-phase COMPLETED
```

## Policy constants
`TOLERANCE = 0.05`, `HIGH_VALUE_THRESHOLD = 10_000.00`,
external ceiling 30 req / min, worker self-limit 20 req / min.

## Rollback
No production side-effects: the ERP is a local SQLite table
(`mvp/erp_sim.db`). Delete the file to reset.

## Known limitations
- Extraction operates on structured input (CSV). The real pipeline would
  prepend an OCR / layout step feeding the same canonical record shape.
- No FX conversion: currency on the sample is honoured but not translated.
- Handwritten-only invoices and live ERP credentials remain out of scope.

## Next steps for the customer
1. Plug the OCR / layout component in front of SYS-01 using the same
   `ExtractedInvoice` shape.
2. Replace the SQLite `erp_postings` table with the real ERP write using
   the same `(supplier_id, invoice_number)` idempotency key.
3. Expand the labeled sample to ~200 invoices and re-run the harness.
