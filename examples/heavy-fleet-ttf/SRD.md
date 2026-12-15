# Software Requirements Document (SRD)

## 1. Requirements Traceability Matrix

| BRD ID | System ID | Technical Capability | Verification Method |
|--------|-----------|----------------------|---------------------|
| REQ-01 | SYS-01 | Pure-Python Kaplan-Meier estimator handling right-censored runs (event=0/1) | Eval check verifies exact S(t) and median TTF T50 |
| REQ-02 | SYS-02 | Live telematics endpoint filtering load_factor_pct < 15 & shifting to SEVERE_DUTY | POST /api/v1/telemetry returns updated RUL hours |
| REQ-03 | SYS-03 | Governed ERP gate checking depot spare stock & blocking duplicate open tickets | Replayed critical packet returns SUPPRESSED_DUPLICATE |
| REQ-04 | SYS-04 | Loop-safe ERP sync worker (12 req/min, max 3 retries) with full audit trace | Multi-step simulation passes 429 burst & loop checks |
| REQ-04 | SYS-05 | Multi-Sector Fleet Survival Curve & Work-Order Dashboard | GET /api/v1/assets returns sector, RUL, stock & ERP ticket ID |

## 2. Architecture & Technology Stack

- **Math Engine**: Pure Python 3.11 (math, statistics) Kaplan-Meier estimator — zero native binary dependencies.
- **Backend**: FastAPI + Uvicorn + SQLite (`mvp/heavy_fleet_pdm.db`).
- **Frontend**: Server-rendered HTML + Tailwind CSS + inline SVG Kaplan-Meier step-function chart with sector filter pills (MINING, AGRICULTURE, OIL_GAS, CONSTRUCTION).
- **External Integration**: Built-in mock Enterprise ERP endpoint (`/mock-erp/work-orders`) enforcing 15 req/min and idempotency keys.

## 3. Functional Specifications

- **SYS-01 (Kaplan-Meier Estimator)**: Computes S(t) = prod_{t_i <= t} (1 - d_i / n_i) per regime (STANDARD_DUTY, SEVERE_DUTY) from (duration_hours, event_observed) records and derives median Time-to-Failure T50 where S(t) <= 0.50.
- **SYS-02 (Telematics & RUL Evaluator)**: POST /api/v1/telemetry ignores warmup idle states (load_factor_pct < 15 -> IGNORED_IDLE). Otherwise classifies regime as SEVERE_DUTY if vibration_rms_mms > 4.5 or (oil_temp_c > 82.0 and load_factor_pct > 80), else STANDARD_DUTY. Computes rul_hours = max(0, T50(regime) - engine_hours) and current survival probability S(engine_hours).
- **SYS-03 (Governed ERP Decision Gate)**: When rul_hours < 240 (10-day field logistics lead time):
  1. Checks WorkOrder table for any active ticket (QUEUED or DISPATCHED) on asset_id. If found, logs SUPPRESSED_DUPLICATE.
  2. Attaches spare_qty for the asset's spare_part_code and sets priority (PRIORITY_1_EXPEDITE_PARTS if spare_qty == 0, else PRIORITY_2_PLANNED_SWAP).
  3. Enqueues WorkOrder with deterministic idempotency_key = f"{asset_id}:{regime}:{int(T50)}".
- **SYS-04 (Loop-Safe ERP Worker)**: Dispatches queued orders every 5.0s (12 req/min), retries HTTP 429 up to max_attempts = 3, and records every state transition in AuditLog.

## 4. Data Models & API Contracts

### Entities

- **HeavyAsset**: asset_id (TEXT PK), sector (TEXT), asset_name (TEXT), engine_hours (REAL), spare_part_code (TEXT), spare_qty (INT), health_status (TEXT)
- **ComponentHistory**: id (INTEGER PK), regime (TEXT), duration_hours (REAL), event_observed (INT) (1=failure, 0=right-censored scheduled rebuild/off-hire)
- **WorkOrder**: id (TEXT PK), asset_id (TEXT FK), idempotency_key (TEXT UNIQUE), priority (TEXT), status (TEXT), erp_wo_number (TEXT), attempts (INT)
- **AuditLog**: id (INTEGER PK), asset_id (TEXT), decision (TEXT), detail (TEXT), created_at (DATETIME)

### Endpoints

- POST /api/v1/telemetry — Request: `{"asset_id": "MIN-HT-01", "engine_hours": 4120, "vibration_rms_mms": 5.1, "oil_temp_c": 84.5, "load_factor_pct": 88}`
- GET /api/v1/survival-curves — Returns (hours, survival_prob) step points for STANDARD_DUTY and SEVERE_DUTY.
- GET /api/v1/assets — Returns sector, live RUL, current S(t), depot spare stock, and ERP work-order status.
