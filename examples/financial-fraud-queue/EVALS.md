# Evals

## OLA matrix

| OLA | REQ | What we measure | Target |
| :-- | :-- | :-- | :-- |
| OLA-1 | REQ-01 | No customer-action columns in queue | 0 action_ / decline / freeze / block / hold |
| OLA-2 | REQ-02 | Queue capacity | len(queue) <= 180 |
| OLA-3 | REQ-03 | Classifier discrimination on Oct 2025 | PR-AUC >= 0.10 and ROC-AUC >= 0.70 |
| OLA-4 | REQ-04 | Non-negative expected net in queue | 0 rows with expected_net_value_myr < 0 |
| OLA-5 | REQ-05 | Replay key uniqueness and format | 0 duplicates; all match fraud-review:2025-11:<txn> |
| OLA-6 | REQ-06 | Reason codes present | 0 queue rows with empty reason_codes |
| OLA-7 | REQ-07 | Run manifest present | all declared fields present; deterministic hashes |
| OLA-8 | REQ-08 | Subgroup diagnostics | 4 tables; sparse cells flagged |

## Negative tests
- N-1: mvp code does not import anything from evaluation/.
- N-2: forbidden columns (confirmed_fraud, fraud_loss_amount, dispute_*,
       chargeback_*) are refused by the classifier on construction.

## Measurement harness
`scripts/verify_ola.py` runs `python -m examples.financial-fraud-queue.mvp.run`
in-process, loads the outputs, applies the checks above, and writes
`VERIFICATION.md` with `[PASS]` / `[FAIL]` rows.
