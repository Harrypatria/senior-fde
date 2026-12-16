# MVP Verification & Eval Report — Multi-Sector Heavy Equipment PdM

- **Generated**: 2026-12-16T09:55:54.966226Z
- **Base URL**: http://127.0.0.1:8000
- **Smoke test**: PASS (`skills/senior-fde-verify/scripts/smoke_test.py`)

```
[PASS] http://127.0.0.1:8000/ -> HTTP 200
[PASS] http://127.0.0.1:8000/api/v1/assets -> HTTP 200
[PASS] http://127.0.0.1:8000/api/v1/survival-curves -> HTTP 200
[PASS] http://127.0.0.1:8000/health -> HTTP 200
[PASS] MVP runtime smoke test succeeded.
```

## Acceptance Matrix

| BRD ID | System ID | Scenario | Status |
|--------|-----------|----------|--------|
| REQ-01 | SYS-01 | Kaplan-Meier T50 ordering + censoring | PASS |
| REQ-02 | SYS-02 | Idle filter + severe-duty shift + RUL<240 | PASS |
| REQ-03 | SYS-03 | Replay burst idempotent suppression | PASS |
| REQ-04 | SYS-04 | ERP 429 back-off + circuit breaker | PASS |

## Test 1 — REQ-01 / SYS-01: Kaplan-Meier right-censored T50 ordering

- **Status**: PASS
- **Assertion**: SEVERE_DUTY T50 (4300.0) < STANDARD_DUTY T50 (6900.0) and both regimes have censored runs (6, 6).

### Runtime HTTP evidence

```json
[
  {
    "ts": "2026-12-16T09:55:53.776106Z",
    "method": "GET",
    "url": "/api/v1/survival-curves",
    "status": 200,
    "ms": 0.0,
    "summary": {
      "STANDARD_DUTY": {
        "median_ttf": 6900.0,
        "total_runs": 12,
        "censored_runs": 6,
        "points": 13
      },
      "SEVERE_DUTY": {
        "median_ttf": 4300.0,
        "total_runs": 12,
        "censored_runs": 6,
        "points": 13
      }
    }
  }
]
```

## Test 2 — REQ-02 / SYS-02: Idle filter + severe-duty regime shift & lead-time breach

- **Status**: PASS
- **Assertion**: Idle packet returns IGNORED_IDLE; high-vibration packet shifts regime to SEVERE_DUTY with rul_hours < 240.

### Runtime HTTP evidence

```json
[
  {
    "ts": "2026-12-16T09:55:53.797070Z",
    "method": "POST",
    "url": "/api/v1/telemetry",
    "body": {
      "asset_id": "MIN-HT-01",
      "engine_hours": 3800,
      "vibration_rms_mms": 1.0,
      "oil_temp_c": 60.0,
      "load_factor_pct": 10
    },
    "status": 202,
    "ms": 21.0,
    "response": {
      "decision": "IGNORED_IDLE",
      "asset_id": "MIN-HT-01"
    }
  },
  {
    "ts": "2026-12-16T09:55:53.839993Z",
    "method": "POST",
    "url": "/api/v1/telemetry",
    "body": {
      "asset_id": "MIN-HT-01",
      "engine_hours": 4100,
      "vibration_rms_mms": 5.2,
      "oil_temp_c": 85.0,
      "load_factor_pct": 90
    },
    "status": 202,
    "ms": 42.9,
    "response": {
      "decision": "WORK_ORDER_QUEUED",
      "work_order_id": "WO-25BA21AC68",
      "priority": "PRIORITY_2_PLANNED_SWAP",
      "regime": "SEVERE_DUTY",
      "rul_hours": 200.0,
      "survival_prob": 0.8333,
      "median_ttf": 4300.0
    }
  }
]
```

## Test 3 — REQ-03 / SYS-03: Idempotent duplicate suppression under replay burst

- **Status**: PASS
- **Assertion**: 8 identical critical packets in 0.156s → exactly 1 WORK_ORDER_QUEUED and 7 SUPPRESSED_DUPLICATE (observed: {'WORK_ORDER_QUEUED': 1, 'SUPPRESSED_DUPLICATE': 7, 'OTHER': 0}).

### Runtime HTTP evidence

```json
[
  {
    "ts": "2026-12-16T09:55:53.868557Z",
    "method": "POST",
    "url": "/api/v1/telemetry",
    "body": {
      "asset_id": "OG-PMP-03",
      "engine_hours": 4550,
      "vibration_rms_mms": 5.5,
      "oil_temp_c": 85.0,
      "load_factor_pct": 90
    },
    "status": 202,
    "ms": 28.6,
    "response": {
      "decision": "WORK_ORDER_QUEUED",
      "work_order_id": "WO-5B5315944A",
      "priority": "PRIORITY_1_EXPEDITE_PARTS",
      "regime": "SEVERE_DUTY",
      "rul_hours": 0.0,
      "survival_prob": 0.5,
      "median_ttf": 4300.0
    },
    "decision": "WORK_ORDER_QUEUED",
    "i": 0
  },
  {
    "ts": "2026-12-16T09:55:53.883396Z",
    "method": "POST",
    "url": "/api/v1/telemetry",
    "body": {
      "asset_id": "OG-PMP-03",
      "engine_hours": 4550,
      "vibration_rms_mms": 5.5,
      "oil_temp_c": 85.0,
      "load_factor_pct": 90
    },
    "status": 202,
    "ms": 14.8,
    "response": {
      "decision": "SUPPRESSED_DUPLICATE",
      "regime": "SEVERE_DUTY",
      "rul_hours": 0.0
    },
    "decision": "SUPPRESSED_DUPLICATE",
    "i": 1
  },
  {
    "ts": "2026-12-16T09:55:53.914069Z",
    "method": "POST",
    "url": "/api/v1/telemetry",
    "body": {
      "asset_id": "OG-PMP-03",
      "engine_hours": 4550,
      "vibration_rms_mms": 5.5,
      "oil_temp_c": 85.0,
      "load_factor_pct": 90
    },
    "status": 202,
    "ms": 30.7,
    "response": {
      "decision": "SUPPRESSED_DUPLICATE",
      "regime": "SEVERE_DUTY",
      "rul_hours": 0.0
    },
    "decision": "SUPPRESSED_DUPLICATE",
    "i": 2
  },
  {
    "ts": "2026-12-16T09:55:53.927481Z",
    "method": "POST",
    "url": "/api/v1/telemetry",
    "body": {
      "asset_id": "OG-PMP-03",
      "engine_hours": 4550,
      "vibration_rms_mms": 5.5,
      "oil_temp_c": 85.0,
      "load_factor_pct": 90
    },
    "status": 202,
    "ms": 13.4,
    "response": {
      "decision": "SUPPRESSED_DUPLICATE",
      "regime": "SEVERE_DUTY",
      "rul_hours": 0.0
    },
    "decision": "SUPPRESSED_DUPLICATE",
    "i": 3
  },
  {
    "ts": "2026-12-16T09:55:53.939190Z",
    "method": "POST",
    "url": "/api/v1/telemetry",
    "body": {
      "asset_id": "OG-PMP-03",
      "engine_hours": 4550,
      "vibration_rms_mms": 5.5,
      "oil_temp_c": 85.0,
      "load_factor_pct": 90
    },
    "status": 202,
    "ms": 10.4,
    "response": {
      "decision": "SUPPRESSED_DUPLICATE",
      "regime": "SEVERE_DUTY",
      "rul_hours": 0.0
    },
    "decision": "SUPPRESSED_DUPLICATE",
    "i": 4
  },
  {
    "ts": "2026-12-16T09:55:53.963474Z",
    "method": "POST",
    "url": "/api/v1/telemetry",
    "body": {
      "asset_id": "OG-PMP-03",
      "engine_hours": 4550,
      "vibration_rms_mms": 5.5,
      "oil_temp_c": 85.0,
      "load_factor_pct": 90
    },
    "status": 202,
    "ms": 24.3,
    "response": {
      "decision": "SUPPRESSED_DUPLICATE",
      "regime": "SEVERE_DUTY",
      "rul_hours": 0.0
    },
    "decision": "SUPPRESSED_DUPLICATE",
    "i": 5
  },
  {
    "ts": "2026-12-16T09:55:53.980002Z",
    "method": "POST",
    "url": "/api/v1/telemetry",
    "body": {
      "asset_id": "OG-PMP-03",
      "engine_hours": 4550,
      "vibration_rms_mms": 5.5,
      "oil_temp_c": 85.0,
      "load_factor_pct": 90
    },
    "status": 202,
    "ms": 16.5,
    "response": {
      "decision": "SUPPRESSED_DUPLICATE",
      "regime": "SEVERE_DUTY",
      "rul_hours": 0.0
    },
    "decision": "SUPPRESSED_DUPLICATE",
    "i": 6
  },
  {
    "ts": "2026-12-16T09:55:53.996120Z",
    "method": "POST",
    "url": "/api/v1/telemetry",
    "body": {
      "asset_id": "OG-PMP-03",
      "engine_hours": 4550,
      "vibration_rms_mms": 5.5,
      "oil_temp_c": 85.0,
      "load_factor_pct": 90
    },
    "status": 202,
    "ms": 16.1,
    "response": {
      "decision": "SUPPRESSED_DUPLICATE",
      "regime": "SEVERE_DUTY",
      "rul_hours": 0.0
    },
    "decision": "SUPPRESSED_DUPLICATE",
    "i": 7
  }
]
```

## Test 4 — REQ-04 / SYS-04: ERP 429 back-off + circuit breaker at attempts==3

- **Status**: PASS
- **Assertion**: Mock ERP returned HTTP 429 10× under burst; dispatch-once observed RATE_LIMITED 3× with attempts climbing to 3; endpoint returned CIRCUIT_OPEN after 4 iterations (cap=6, no infinite loop).

### Runtime HTTP evidence

```json
[
  {
    "ts": "2026-12-16T09:55:54.117438Z",
    "note": "Bucket drain: 25 rapid POST /mock-erp/work-orders",
    "status_codes": [
      201,
      201,
      201,
      201,
      201,
      201,
      201,
      201,
      201,
      201,
      201,
      201,
      201,
      201,
      201,
      429,
      429,
      429,
      429,
      429,
      429,
      429,
      429,
      429,
      429
    ],
    "http_429_count": 10
  },
  {
    "ts": "2026-12-16T09:55:54.401417Z",
    "method": "POST",
    "url": "/api/v1/dispatch-once",
    "status": 200,
    "ms": 284.0,
    "response": {
      "dispatched": 0,
      "status": "RATE_LIMITED",
      "attempts": 1
    },
    "i": 0
  },
  {
    "ts": "2026-12-16T09:55:54.688002Z",
    "method": "POST",
    "url": "/api/v1/dispatch-once",
    "status": 200,
    "ms": 286.6,
    "response": {
      "dispatched": 0,
      "status": "RATE_LIMITED",
      "attempts": 2
    },
    "i": 1
  },
  {
    "ts": "2026-12-16T09:55:54.952115Z",
    "method": "POST",
    "url": "/api/v1/dispatch-once",
    "status": 200,
    "ms": 264.1,
    "response": {
      "dispatched": 0,
      "status": "RATE_LIMITED",
      "attempts": 3
    },
    "i": 2
  },
  {
    "ts": "2026-12-16T09:55:54.961974Z",
    "method": "POST",
    "url": "/api/v1/dispatch-once",
    "status": 200,
    "ms": 9.9,
    "response": {
      "dispatched": 0,
      "status": "CIRCUIT_OPEN"
    },
    "i": 3
  },
  {
    "ts": "2026-12-16T09:55:54.966226Z",
    "method": "GET",
    "url": "/api/v1/audit?limit=50",
    "status": 200,
    "rows_returned": 10
  }
]
```

---

**Overall**: PASS
