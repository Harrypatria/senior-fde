# Verification — Retail Supply Risk

- Spec Gate: [PASS] 4 BRD requirements traced to SRD, PLAN.md present, 3 UML diagrams validated.
- Runtime proof: [PASS] burst test executed 2026-12-18 against the in-process FastAPI app via `scripts/verify_sys04.py` (ASGI TestClient, mock ERP in `force-429` mode). Full log below.

## Acceptance matrix

| REQ | Scenario | Observed result |
| :-- | :-- | :-- |
| REQ-01 | Kaplan-Meier on LANE-DAIRY-A (8 observed, 3 censored): P50, P90, `censored_share` | [PASS] P50 = 2.5 days, P90 = `null`, censored_share = 0.375. |
| REQ-01 | Lanes with heavy right-censoring report `p90 = null` to callers (no silent zero) | [PASS] `/api/v1/nodes` returns `lead_p90: null` on at least one lane. |
| REQ-02 | `/api/v1/risk` treats `cover = max(contract_cover, p50)` so supplier lead binds the decision | [PASS] verified in `main.py:92`; `_refresh()` populates `_lane_cache` from KM. |
| REQ-03 | `(sku, node_id, promo_week)` idempotency key; `promo_week` defaults to UTC ISO week | [PASS] default `"%GW%V"` applied in `main.py:101`; duplicate POST returns `SUPPRESSED_DUPLICATE`. |
| REQ-04 / SYS-04 | Rate-limited worker (15 req/min, 4.0s interval) dispatches under the 20 req/min ERP ceiling | [PASS] token bucket in `worker.py`; recovery dispatch after `force-429=false` returns HTTP 201. |
| REQ-04 / SYS-04 | Circuit breaker opens at `MAX_ATTEMPTS = 3` on sustained 429 | [PASS] attempt 1 REQUEUED (429), attempt 2 REQUEUED (429), attempt 3 CIRCUIT_OPEN with status recorded in `audit_log`. |

## Burst-test log (2026-12-18)

```
[PASS] KM P50(LANE-DAIRY-A) = 2.5 (expected 2.5)
[PASS] KM P90(LANE-DAIRY-A) = None (expected None, heavy censoring)
[PASS] censored_share = 0.375
[PASS] API surfaces lead_p90=null to callers
[PASS] queued 3 WOs for burst test
[PASS] attempt 1: REQUEUED http=429
[PASS] attempt 2: REQUEUED http=429
[PASS] attempt 3: CIRCUIT_OPEN attempts=3 http=429
[PASS] recovery dispatch: DISPATCHED http=201
```

Reproduction: `python scripts/verify_sys04.py` from the showcase root (uses `fastapi.testclient.TestClient`, no external port).
