# HANDOFF — Retail Multi-Node Supply Risk and Allocation

## 1. Senior FDE Deliverable Brief

A FastAPI service that reads node-SKU inventory and supplier lead-time history, decides each SKU as `HEALTHY` / `TRANSFER_QUEUED` / `SUPPRESSED_DUPLICATE`, and dispatches approved transfers to a rate-limited mock ERP under a circuit breaker.

Material behaviour:
- **Lead-time estimator** uses Kaplan-Meier on right-censored lead times. Lanes with heavy censoring return `p90 = null` rather than a silent low estimate (REQ-01).
- **Risk decision** uses `cover = max(contract_cover_days, KM P50)`, so suppliers' observed lead times actually bind the recommendation (REQ-02).
- **Idempotency** keys on `(sku, node_id, promo_week)` with `promo_week` defaulting to the request's UTC ISO week; duplicates return `SUPPRESSED_DUPLICATE` (REQ-03).
- **SYS-04 worker** dispatches at 15 req/min (one every 4.0s) under the 20 req/min ERP ceiling; three sustained 429s open the circuit for that work order and audit-log the event (REQ-04).

Runtime proof: `scripts/verify_sys04.py` passes all 9 checks in-process via `TestClient`; see `VERIFICATION.md` for the row-by-row acceptance matrix.

## 2. Three-Minute Live Demo Script

Run from `examples/retail-supply-risk/` using the line that matches your shell:

```bash
# macOS / Linux / Git Bash
PYTHONPATH=. uvicorn mvp.main:app --port 8001

# Windows PowerShell
$env:PYTHONPATH="."; uvicorn mvp.main:app --port 8001

# Windows cmd.exe
set PYTHONPATH=. && uvicorn mvp.main:app --port 8001
```

Then in a second terminal:

```bash
# 1. Lead-times: show KM with null P90 on heavily censored lanes
curl -s localhost:8001/api/v1/lead-times | python -m json.tool
# Expect: LANE-DAIRY-A -> p50=2.5, p90=null, censored_share=0.375

# 2. Nodes: show risk + KM fields side-by-side
curl -s localhost:8001/api/v1/nodes | python -m json.tool | head -40

# 3. Trigger a transfer on a HIGH-risk node
curl -s -X POST localhost:8001/api/v1/risk \
  -H 'content-type: application/json' \
  -d '{"node_id":"STORE-101","sku":"SKU-DAIRY-01","on_hand":0}'
# Expect: {"decision":"TRANSFER_QUEUED","transfer_id":"TO-...","dos_days":0.0}

# 4. Idempotency: replay identical request
curl -s -X POST localhost:8001/api/v1/risk \
  -H 'content-type: application/json' \
  -d '{"node_id":"STORE-101","sku":"SKU-DAIRY-01","on_hand":0}'
# Expect: {"decision":"SUPPRESSED_DUPLICATE", ...}

# 5. Circuit-breaker drill: force 429 then dispatch three times
curl -s -X POST 'localhost:8001/mock-erp/force-429?on=true'
curl -s -X POST localhost:8001/api/v1/dispatch-once   # REQUEUED  http=429
curl -s -X POST localhost:8001/api/v1/dispatch-once   # REQUEUED  http=429
curl -s -X POST localhost:8001/api/v1/dispatch-once   # CIRCUIT_OPEN attempts=3

# 6. Recovery
curl -s -X POST 'localhost:8001/mock-erp/force-429?on=false'
curl -s -X POST localhost:8001/api/v1/dispatch-once   # DISPATCHED http=201
```

## 3. Customer Deliverables Index

| Artefact | Path |
| :-- | :-- |
| Discovery | `DISCOVERY.md` |
| Recon | `RECON.md` |
| Business requirements (REQ-01..04) | `BRD.md` |
| System requirements (SYS-01..05) | `SRD.md` |
| UML (use case, data model, activity) | `uml/use-case.mmd`, `uml/data-model.mmd`, `uml/activity-flow.mmd` |
| Atomic plan | `PLAN.md` |
| Runnable MVP | `mvp/` |
| Verification (6 [PASS] rows) | `VERIFICATION.md` |
| Reproducible burst test | `scripts/verify_sys04.py` |
| State machine (phase ledger) | `STATE.md` |

## 4. Production Hardening Roadmap

Clear separation between the MVP vertical slice and the Phase-2 production surface the customer owns next:

| Area | MVP stub | Phase-2 production |
| :-- | :-- | :-- |
| ERP integration | In-process `/mock-erp/transfer-orders` with `force-429` toggle | Real SAP S/4HANA PO/TO adapter with OAuth2 and vendor-maintained schema |
| Store | SQLite in `mvp/retail_risk.db` | Managed PostgreSQL with Liquibase migrations; separate OLTP and OLAP replicas |
| Identity | None | Customer IdP / SSO (OIDC), per-role scopes on `/api/v1/*` |
| Observability | `audit_log` table + stdout | OpenTelemetry traces, Grafana dashboards per `senior-fde-rollout` reference |
| Deploy | `uvicorn` on laptop | Containerised, Helm / Terraform, blue-green with the ramp plan in `senior-fde-rollout` |
| Enablement | README | Role-based curriculum per `senior-fde-enable` |
| Reusable assets | — | Published skill templates per `senior-fde-codify` |

## 5. Known limitations transferred to the customer

- `/api/v1/dispatch-once` is HTTP-triggered; Phase-2 replaces this with a background task scheduler.
- Censored P90 is reported as `null`; downstream dashboards must render null, not zero.
- Rate limits are literal (15 and 20 req/min). Any change to either requires editing exactly one line per side; the spec gate enforces no third value appears in BRD / SRD / PLAN.
