# Verification — Retail Supply Risk

- Spec Gate: [PASS] 4 BRD requirements traced to SRD, PLAN.md present, 3 UML diagrams validated.
- Runtime eval: **deferred**. No per-REQ `[PASS]` or `[FAIL]` rows have been produced yet. The completion gate (`validate_spec.py --target-phase COMPLETED`) MUST refuse while this line stands.

## Known gaps blocking COMPLETED

| REQ / SYS | Gap | Owner |
| :-- | :-- | :-- |
| REQ-04 / SYS-04 | Rate-limited worker, retry loop, and circuit breaker are not implemented in `mvp/*.py`. | TBD |
| REQ-01 | `fit_lead_times` returns naive percentiles; censored rows are discarded. P90 should be `null` with `censored_share` when the survival curve never crosses 0.9. | TBD |
| REQ-02 | P50 / P90 lead-time values are not fed into the risk decision in `/api/v1/risk`. | TBD |
| REQ-03 | Idempotency key must derive `promo_week` from the request (now fixed); regression test required. | TBD |

## Acceptance matrix (empty until runtime proof lands)

| REQ | Scenario | Observed result |
| :-- | :-- | :-- |
| REQ-01 | Kaplan-Meier on LANE-DAIRY-A (8 obs, 3 censored) returns P50 2.5 and P90 `null` | **pending** |
| REQ-02 | `/api/v1/risk` response contains `lead_p50` and `lead_p90` fields drawn from REQ-01 | **pending** |
| REQ-03 | Same `(sku, node_id, promo_week)` posted twice returns one QUEUED + one SUPPRESSED_DUPLICATE | **pending** |
| REQ-04 | Burst to `/mock-erp/transfer-orders` returns HTTP 429; worker trips circuit at attempts == 3 | **pending** |

Once every row has an observed `[PASS]` line, `STATE.md` may advance to `09-HANDOFF`.
