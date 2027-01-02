# Data dictionary

## Transaction fields
`transaction_id` unique event key; `event_timestamp` ISO timestamp; `customer_id`, `merchant_id` join keys; `amount` transaction amount in MYR; `currency`; `channel`; `entry_mode`; `hour_local`; `merchant_category`; `merchant_country`; `usual_country`; `country_mismatch`; `cvv_result`; `avs_result`; `device_age_days`; `device_count_30d`; `ip_risk_score` (0–1 synthetic signal); `transactions_1h`, `transactions_24h`; `account_age_days`; `prior_dispute_count`; `avg_monthly_card_spend`; `customer_tier`; `merchant_age_days`; `merchant_baseline_risk` (0–1 synthetic prior); `digital_wallet_enabled`.

`event_month` exists only in historical training and supports chronological splits; it is not a behavioural predictor. `confirmed_fraud` is the historical supervised-learning target. `fraud_loss_amount` is an outcome-only field for descriptive loss analysis and must be excluded from every feature matrix. Neither field exists in the unlabelled scoring snapshot.

## Context files
`customer_context.csv` contains one row per customer. `merchant_context.csv` contains one row per merchant. Device extracts repeat selected pre-authorisation fields keyed by transaction ID to support feed reconciliation.

## Operating policy
`operating_policy.csv` contains review capacity, unit costs, recovery assumption and scoring period. Amounts are MYR.

## Hidden evaluator fields
Evaluator-only `scoring_truth.csv` contains November `confirmed_fraud`, `fraud_loss_amount`, and `chargeback_confirmed_at`. These are hidden scoring outcomes and must never be joined into participant modelling or decision workflows.
