# SRD - Card-not-present fraud investigation prioritisation

## Traceability
REQ-01 -> SYS-01. REQ-02 -> SYS-02. REQ-03 -> SYS-03. REQ-04 -> SYS-04.
REQ-05 -> SYS-05. REQ-06 -> SYS-06. REQ-07 -> SYS-07. REQ-08 -> SYS-08.

## System contracts

### SYS-01 Human-review boundary (REQ-01)
- `mvp/run.py` writes only the six deliverables. No module calls out to a
  customer system. `investigation_queue.csv` contains no field whose name
  contains `action_`, `decline`, `freeze`, `block` or `hold`.
- Unit test: verify_ola.py OLA-1 greps the queue columns.

### SYS-02 Queue capacity (REQ-02)
- Final queue is truncated to `min(180, n_positive_expected_net)`.
- Rank is 1..len(queue), unique and consecutive.
- Unit test: verify_ola.py OLA-2 asserts `len(queue) <= 180`.

### SYS-03 Fraud classifier (REQ-03)
- Allowlisted features only (authorisation-time):
  `amount`, `channel`, `entry_mode`, `hour_local`, `merchant_category`,
  `country_mismatch`, `cvv_result`, `avs_result`, `device_age_days`,
  `device_count_30d`, `ip_risk_score`, `transactions_1h`, `transactions_24h`,
  `account_age_days`, `prior_dispute_count`, `avg_monthly_card_spend`,
  `customer_tier`, `merchant_age_days`, `merchant_baseline_risk`,
  `digital_wallet_enabled`.
- Explicit forbid list: `confirmed_fraud`, `fraud_loss_amount`, `dispute_*`,
  `chargeback_*`. Startup check raises if any forbidden column is in the
  feature matrix.
- Model: LogisticRegression(max_iter=1000, C=1.0, random_state=42) with
  one-hot for categorical, standard-scale for numeric.
- Split: train `event_month <= 2025-09`, test `event_month == 2025-10`.
- Validation threshold: PR-AUC >= 0.10 and ROC-AUC >= 0.70.

### SYS-04 Expected net value (REQ-04)
- `review_cost_myr = 6.0` (constant from operating_policy.csv).
- `expected_false_positive_friction_myr = (1 - p) * 2.0`.
- `expected_recoverable_loss_myr = p * amount * 0.65`.
- `expected_net_value_myr = expected_recoverable_loss_myr
                          - review_cost_myr
                          - expected_false_positive_friction_myr`.
- Gate: only rows with `expected_net_value_myr >= 0` are eligible.
- Cap `expected_recoverable_loss_myr` at `amount * 0.65`.

### SYS-05 Replay key (REQ-05)
- `replay_key = f"fraud-review:2025-11:{transaction_id}"`.
- Queue is sorted by `expected_net_value_myr desc, transaction_id asc` for
  stable ordering.
- run_manifest.json records sha256 of the queue file so reruns can be
  compared byte-for-byte.

### SYS-06 Reason codes (REQ-06)
- For each selected row, collect applicable codes from:
  - `country_mismatch` -> "country_mismatch"
  - `cvv_result != 'match'` -> "cvv_fail"
  - `avs_result != 'match'` -> "avs_fail"
  - `ip_risk_score >= 0.7` -> "ip_risk_high"
  - `transactions_1h >= 3 or transactions_24h >= 8` -> "velocity_high"
  - `device_age_days <= 30` -> "device_new"
  - `merchant_baseline_risk >= 0.15` -> "merchant_high_risk"
  - `amount >= 1000` -> "amount_high"
- If no code matches, fall back to "model_score_high".

### SYS-07 Run manifest (REQ-07)
- Fields: `run_id`, `scoring_window`, `seed`, `classifier`, `inputs`, `outputs`.
- `inputs` and `outputs` each map filename -> sha256(file bytes).
- Written to `mvp/out/run_manifest.json` with sort_keys=True.

### SYS-08 Subgroup diagnostics (REQ-08)
- Four tables in `model_card.md`: by `customer_tier`, `channel`,
  `merchant_category`, `country_mismatch`.
- Each table reports: test_rows, positives, precision@queued, queue_share.
- Any subgroup with fewer than 30 test rows is marked `SPARSE`.

## Rate limits and quotas
- Queue cap: 180 rows per monthly batch.
- Review cost: MYR 6.0 per investigation.
- False-positive friction: MYR 2.0 per review.
- Recovery rate: 0.65 of transaction amount.
