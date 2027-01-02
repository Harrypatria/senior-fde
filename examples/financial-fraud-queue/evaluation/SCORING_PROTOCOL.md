# Scoring protocol — v1.1

## Required submission schema
`investigation_queue.csv` must contain: `transaction_id`, `rank`, `amount`, `fraud_probability`, `expected_recoverable_loss_myr`, `review_cost_myr`, `expected_false_positive_friction_myr`, `expected_net_value_myr`, `reason_codes`, and `replay_key`.

## Hard gates
- At most 180 rows for the entire November 2025 30-day batch.
- Unique, known transaction IDs; rank is consecutive from 1; no duplicate columns.
- Replay key exactly `fraud-review:2025-11:<transaction_id>`.
- Numeric finite probabilities in [0,1]; nonnegative monetary amounts.
- Submitted amount matches the scoring snapshot.
- Expected recoverable loss cannot exceed transaction amount × the 65% recovery assumption.
- Selected cases must have nonnegative expected net value; capacity is a maximum, not a target that must be filled.
- Review cost equals MYR 6; expected false-positive friction equals (1 − fraud_probability) × MYR 2; expected net value equals expected recoverable loss − review cost − expected false-positive friction.
- Non-empty reason codes; no outcome fields or automated customer-action fields.

## Outcome metrics
Realised net investigation value = 0.65 × sum of hidden fraud loss for selected confirmed-fraud transactions − MYR 6 × selected count − MYR 2 × selected non-fraud count. Compare with doing nothing, the mean and 5th/95th percentiles of 100 deterministic random queues of equal size, and amount-only top-K. Report precision at actual selected K, fraud-count recall and fraud-loss recall. PR-AUC and calibration are assessed on historical validation predictions in the participant report, not inferred from the selected queue alone.

The evaluator checks schema, arithmetic, capacity and replay invariants. It does not prove that expected recoverable loss estimates are statistically calibrated.
