# Recon

## Data landscape
- `historical_training.csv`: 90,000 rows covering Feb 2025 .. Oct 2025.
  Label `confirmed_fraud` present; base rate about 1-2 percent.
- `scoring_snapshot.csv`: 12,000 unlabelled rows in the 30-day November 2025
  batch. No `confirmed_fraud` column.
- `device_signals.csv` / `scoring_device_signals.csv`: joinable on
  `transaction_id`; used only for feature reconciliation, not as targets.
- `customer_context.csv` and `merchant_context.csv`: entity lookups.
  `customer_tier` and `merchant_category` flow into features; neither is an
  automatic decision rule.
- `operating_policy.csv`: canonical source for cap (180), review cost (MYR 6),
  friction (MYR 2), recovery (0.65), scoring window (2025-11-01 .. 2025-11-30).

## Semantic ontology
- Authorisation-time fields (allowed at scoring): amount, channel, entry_mode,
  hour_local, merchant_category, country_mismatch, cvv_result, avs_result,
  device_age_days, device_count_30d, ip_risk_score, transactions_1h,
  transactions_24h, account_age_days, prior_dispute_count,
  avg_monthly_card_spend, customer_tier, merchant_age_days,
  merchant_baseline_risk, digital_wallet_enabled.
- Post-decision fields (forbidden at scoring): confirmed_fraud,
  fraud_loss_amount, dispute_*, chargeback_*.

## Known environment quirks
- Chronological split is mandatory. Random split leaks future into past.
- Label prevalence is low; ROC-AUC alone is not enough, PR-AUC is part of
  the OLA.
- Some subgroups (e.g. country mismatch with premium tier) will be sparse
  in the test slice. Flag, do not score.

## Boundary rules
- `mvp/` reads only `data/`. `evaluation/hidden/` is off-limits to mvp.
- `scripts/verify_ola.py` is the only code that reads `evaluation/hidden/`.
- No module makes a network call. No module writes a customer-action column.
