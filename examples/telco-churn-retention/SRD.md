# SRD

Each SYS-XX names the contract and the REQ-XX it carries.

## SYS-01 Eligibility gate (REQ-01)
Reads `scoring_snapshot.csv`. For each customer, emits either an exclusion row
or an eligible row.
- Exclude if `marketing_consent == False` (reason: `consent_withdrawn`).
- Exclude if `vulnerability_flag == True` (reason: `vulnerable`).
- Exclude if `open_complaint_flag == True` (reason: `open_complaint`).
- Reason codes are lower-snake-case and documented in `model_card.md`.
- Multiple reasons concatenate with `|` in deterministic order.

## SYS-02 Network router (REQ-02)
Reads eligible rows from SYS-01. A customer with
`network_outage_minutes_30d >= 100` is routed to the service-action queue with
`routing_reason = network_driven`. The router never produces a discount
recommendation.

## SYS-03 Baseline churn classifier (REQ-03, REQ-08)
Trains on `historical_training.csv` with a scikit-learn pipeline:
- Feature allowlist (no post-decision fields):
  `tenure_months`, `service_type`, `contract_type`, `monthly_revenue_myr`,
  `monthly_contribution_margin_myr`, `network_outage_minutes_30d`,
  `complaints_90d`, `support_contacts_90d`, `late_payment_flag`,
  `bill_shock_flag`, `usage_value_mb` (post SYS-08 normalisation),
  `data_sessions`, `voice_minutes`, `roaming_days`, `app_logins_30d`,
  `price_sensitivity_index`, `network_quality_index`, `billing_dispute_flag`.
- Model: `LogisticRegression(max_iter=1000, random_state=42)` inside a
  `ColumnTransformer` with OneHotEncoder for categorical columns.
- Time-held split: train = Jan-Sep 2025, test = Oct-Nov 2025 by `month`.
- Validation threshold: AUC >= 0.55.

## SYS-04 Treatment responsiveness estimator (REQ-04)
Reads `historical_offer_experiment.csv`. For each
`(service_type_segment, offer_id in {O10, O15, O25})`:
- Aggregates `observed_churn_next_30d` by `customer_id` first (mean per customer
  per arm), then averages across customers in that arm.
- `uplift[seg, offer] = churn_rate_control[seg] - churn_rate_offer[seg, offer]`.
- 95% CI from bootstrap resample at the `customer_id` level (300 iters).
- If 95% CI straddles zero, the cell is marked `inconclusive` and that offer
  is withheld for that segment.

## SYS-05 Offer selector under budget (REQ-05)
For each eligible, non-network-routed customer:
- Candidate offers: O10, O15, O25 where the segment's uplift is not
  `inconclusive`.
- `expected_net = p_baseline * uplift * 3 * monthly_contribution_margin_myr
                - offer_cost - 3`.
- Pick offer with max `expected_net`; skip the customer if max is <= 0.
- Sort remaining candidates by `expected_net` descending.
- Greedy admit: run total of `offer_cost + 3` must stay <= **18,000 MYR**.

## SYS-06 Replay key (REQ-06)
`replay_key = sha256(customer_id | scoring_date | offer_id)` as a 16-char hex
prefix. Checked for uniqueness before writing `call_list.csv`.

## SYS-07 Run manifest (REQ-07)
`run_manifest.json`: `{scoring_date, random_seed, sklearn_version, model,
input_hashes, output_hashes, budget_myr, contact_cost_myr, retention_horizon_months,
network_outage_threshold_min}`. Written after outputs so hashes are of the
produced files.

## SYS-08 Usage normaliser (REQ-08)
For every row in `customer_month.csv` and `scoring_snapshot.csv`:
- If `usage_unit == 'GB'`, `usage_value_mb = usage_value_raw * 1024`.
- If `usage_unit == 'MB'`, `usage_value_mb = usage_value_raw`.
- Any other value raises. SYS-03 and SYS-04 read `usage_value_mb` only.

## Governance
- MVP never reads `evaluation/`. The verification harness (`scripts/verify_ola.py`)
  is the only cross-boundary reader.
- Reasons in `excluded_customers.csv` are the only sensitive fields exposed
  there; no clinical or financial detail is surfaced beyond the reason code.
- `model_card.md` documents target, time boundary, features, validation,
  calibration, limitations, fairness considerations, intended use.
