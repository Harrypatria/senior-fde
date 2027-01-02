# BRD - Card-not-present fraud investigation prioritisation

## Context
A synthetic mid-size operator runs a card-not-present fraud programme. Reviews
are a scarce human resource. The operator needs a ranked queue of
investigations, grounded in evidence available at authorisation time, that
does not act on customers automatically. MYR is illustrative; no real bank,
customer, merchant or regulatory regime is represented.

## In scope
- Produce one investigation queue per scoring batch, up to an operational cap.
- Rank by expected recoverable value net of review cost and false-positive
  friction.
- Justify each alert with reason codes grounded in the transaction record.
- Report subgroup error behaviour so operators can see where the model is
  weakest.
- Allow deterministic reruns with stable replay keys.

## Out of scope
- Automatic decline, freeze, block, or hold on any transaction, card, or
  customer account. Human review only.
- Claims about a real operator, fairness certification or production
  readiness.

## Requirements

**REQ-01 Human review only.** The pipeline must not write or recommend any
automatic customer action. `investigation_queue.csv` carries rank, probability,
expected value and reason codes for a human analyst to act on. OLA-1: 0 rows
contain any field that resembles `action_decline`, `action_freeze`,
`action_block`, or `action_hold`.

**REQ-02 Hard capacity.** The queue for the November 2025 batch must contain
at most 180 rows. The cap is the monthly total, not per day. OLA-2: len(queue)
<= 180.

**REQ-03 Fraud classifier.** A classifier scores every scoring-window
transaction on authorisation-time features only (no `confirmed_fraud`,
`fraud_loss_amount` or any post-dispute field). Validated on a chronological
split (train up to 2025-09, test 2025-10). OLA-3: PR-AUC on the held-out
October slice >= 0.10 and ROC-AUC >= 0.70 (base rate is 0.016, so a
PR-AUC of 0.10 is about 6 times random).

**REQ-04 Expected net value.** Selected rows must have non-negative expected
net value. The formula is `expected_net = p * amount * 0.65 - 6 - (1 - p) * 2`.
Capacity is a maximum, not a target to fill. OLA-4: 0 selected rows have
`expected_net_value_myr < 0`.

**REQ-05 Deterministic replay.** Each queue row carries a replay key equal to
`fraud-review:2025-11:<transaction_id>`. Reruns with the same inputs produce
a byte-identical queue. OLA-5: 0 duplicate replay keys; SHA-256 of the queue
matches across reruns.

**REQ-06 Reason codes.** Each queue row carries one or more human-readable
reason codes grounded in transaction evidence (country_mismatch, ip_risk_high,
cvv_fail, avs_fail, velocity_high, device_new, merchant_high_risk, amount_high).
OLA-6: 0 queue rows with empty `reason_codes`.

**REQ-07 Run manifest.** `run_manifest.json` records input SHA-256, output
SHA-256, random seed, classifier identity, and scoring window. OLA-7: every
declared field present; hashes deterministic across reruns.

**REQ-08 Subgroup diagnostics.** `model_card.md` reports precision and queue
share across customer tier, channel, merchant category and country mismatch,
and flags subgroups with fewer than 30 test rows as sparse. OLA-8: the four
subgroup tables present and all sparse cells flagged.

## Success criteria
All eight OLAs PASS under `scripts/verify_ola.py` against the participant data.
