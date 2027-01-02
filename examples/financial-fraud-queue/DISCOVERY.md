# Discovery

## Business question
Which of the November 2025 card-not-present transactions should be routed to
an investigation queue, and what evidence supports each?

## Who asked
A synthetic mid-size operator's fraud operations team. Reviews are a scarce
human resource capped at 180 per month.

## What success looks like
- A queue of up to 180 ranked alerts, each with a reason-code explanation.
- Non-negative expected net value per selected row.
- Deterministic replay so ops can rerun without duplicating cases.
- Subgroup diagnostics so the team sees where the model is weakest.

## Non-goals
- Any automatic decline, freeze, block or hold. Human review only.
- Claims of real-world calibration, fairness certification, or production
  readiness. MYR and all names are illustrative.

## Inputs and boundaries
- `scoring_snapshot.csv` (12,000 rows, Nov 2025) - to score.
- `historical_training.csv` (90,000 rows, Feb 2025 .. Oct 2025) - to train
  and validate on a chronological split.
- `customer_context.csv`, `merchant_context.csv` - entity context.
- `device_signals.csv`, `scoring_device_signals.csv` - device and IP features.
- `operating_policy.csv` - capacity, unit economics (MYR 6 review cost,
  MYR 2 friction, 0.65 recovery).
- `evaluation/hidden/` - withheld truth, read only by `scripts/verify_ola.py`.

## Constraints
- No post-decision features at scoring time (`confirmed_fraud`,
  `fraud_loss_amount`, dispute or chargeback fields).
- Deterministic pipeline; SHA-256 of queue identical across reruns.
- No customer tier or country used as an automatic decision rule.
