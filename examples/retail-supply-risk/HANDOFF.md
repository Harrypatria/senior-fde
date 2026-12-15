# Handoff — Retail Supply Risk MVP

## 3-Minute Demo
1. Start server from `examples/retail-supply-risk` with `PYTHONPATH=. uvicorn mvp.main:app --port 8001`.
2. Open dashboard; filter HIGH risk nodes.
3. Simulate promo spike → transfer queued.
4. Simulate EDI replay → SUPPRESSED_DUPLICATE.

## Phase-2 Hardening
- Real SAP PO/TO adapter, managed Postgres, SSO, OpenTelemetry.
