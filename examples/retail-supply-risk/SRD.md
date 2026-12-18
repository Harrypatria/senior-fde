# Software Requirements Document (SRD)

## 1. Requirements Traceability Matrix

| BRD ID | System ID | Technical Capability | Verification Method |
| :--- | :--- | :--- | :--- |
| REQ-01 | SYS-01 | Censored lead-time percentile estimator | Eval compares P50/P90 vs fixtures |
| REQ-02 | SYS-02 | Risk + DOS endpoint with promo uplift | POST /api/v1/risk returns dos_days |
| REQ-03 | SYS-03 | Transfer gate + EDI dedup | Replay returns SUPPRESSED_DUPLICATE |
| REQ-04 | SYS-04 | Rate-limited worker (15/min, 3 retries) | 429 burst simulation |
| REQ-04 | SYS-05 | Multi-node risk dashboard | GET /api/v1/nodes |

## 2. Architecture & Technology Stack

- **Math Engine**: Pure Python lead-time percentiles + DOS projection.
- **Backend**: FastAPI + Uvicorn + SQLite.
- **Frontend**: Server-rendered HTML + Tailwind + inline SVG risk bars.
- **External**: Mock ERP `/mock-erp/transfer-orders` at 20 req/min.

## 3. Functional Specifications

- **SYS-01**: From (lead_days, event_observed) estimate P50/P90 lead time per supplier lane.
- **SYS-02**: `dos_days = on_hand / max(velocity * promo_uplift, epsilon)`; risk = HIGH if dos_days < promo_cover_days.
- **SYS-03**: When risk HIGH, enqueue transfer if no open order; idempotency_key = `{sku}:{node}:{promo_week}`.
- **SYS-04**: Worker every 4.0s (15/min target, under 20/min ERP ceiling), max 3 retries on 429.

## 4. Data Models & API Contracts

### Entities

- NodeSku: node_id, sku, on_hand, velocity_per_day, promo_uplift, promo_cover_days
- LeadTimeHistory: supplier_lane, lead_days, event_observed
- TransferOrder: id, sku, node_id, idempotency_key, status, attempts
- AuditLog: decision, detail, created_at

### Endpoints

- POST /api/v1/risk
- GET /api/v1/nodes
- GET /api/v1/lead-times
- POST /mock-erp/transfer-orders

## 5. Governed Deployment

- Rate-limit buffer under ERP 20/min ceiling; circuit breaker at 3 attempts.
- Immutable audit log for all suppress / queue decisions.
