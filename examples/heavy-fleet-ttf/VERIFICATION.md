# MVP Verification & Eval Report — Multi-Sector Heavy Equipment PdM

- **Spec / Simulation**: [PASS] 0 failed check(s).

## Requirement & Eval Acceptance Matrix

| BRD ID | System ID | Simulation / Eval Scenario | Input / Perturbation | Observed Output | Status |
|--------|-----------|----------------------------|----------------------|-----------------|--------|
| REQ-01 | SYS-01 | Kaplan-Meier right-censored accuracy | `GET /api/v1/survival-curves` | SEVERE_DUTY median=4300.0 STANDARD_DUTY median=6900.0 | [PASS] |
| REQ-02 | SYS-02 | Mining vibration/temp regime shift | `{"asset_id": "MIN-HT-01", "engine_hours": 4120, "vibration_r` | status=202 decision=WORK_ORDER_QUEUED regime=SEVERE_DUTY rul=180.0 | [PASS] |
| REQ-03 | SYS-03 | Satellite/cellular replay duplicate suppression | `8 identical critical packets for OG-PMP-03` | queued=1 suppressed=7 | [PASS] |
| REQ-04 | SYS-04 | ERP 429 burst & rate limit | `20 rapid POST /mock-erp/work-orders` | http_429_count=5 | [PASS] |

