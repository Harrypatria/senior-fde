# Model card

## Target
confirmed_fraud (binary).

## Time boundary
Train event_month <= 2025-09, test event_month == 2025-10. Scoring window 2025-11.

## Features (authorisation-time only)
Numeric: amount, hour_local, device_age_days, device_count_30d, ip_risk_score, transactions_1h, transactions_24h, account_age_days, prior_dispute_count, avg_monthly_card_spend, merchant_age_days, merchant_baseline_risk
Categorical: channel, entry_mode, merchant_category, cvv_result, avs_result, customer_tier
Boolean: country_mismatch, digital_wallet_enabled

## Forbidden features (enforced at construction)
confirmed_fraud, fraud_loss_amount, dispute_*, chargeback_*.

## Metrics on Oct 2025 held-out slice
- ROC-AUC: 0.7359
- PR-AUC:  0.1138
- n_train: 81848  n_test: 8152

## Subgroup diagnostics
Precision at the rank the queue implies, and queue share, per subgroup on
the Oct 2025 test slice. Subgroups with fewer than 30 rows are marked SPARSE.

### By customer_tier
| subgroup | test_rows | positives | queued | precision_at_queued | queue_share | sparse |
| :-- | --: | --: | --: | --: | --: | :--: |
| plus | 2017 | 27 | 1749 | 0.0143 | 0.2145 |  |
| premium | 557 | 4 | 442 | 0.009 | 0.0542 |  |
| standard | 5578 | 100 | 4803 | 0.0204 | 0.5892 |  |

### By channel
| subgroup | test_rows | positives | queued | precision_at_queued | queue_share | sparse |
| :-- | --: | --: | --: | --: | --: | :--: |
| ecommerce | 5725 | 103 | 5066 | 0.0199 | 0.6214 |  |
| in_app | 1959 | 22 | 1549 | 0.0136 | 0.19 |  |
| mail_order | 468 | 6 | 379 | 0.0132 | 0.0465 |  |

### By merchant_category
| subgroup | test_rows | positives | queued | precision_at_queued | queue_share | sparse |
| :-- | --: | --: | --: | --: | --: | :--: |
| digital_goods | 1118 | 19 | 965 | 0.0197 | 0.1184 |  |
| food | 1648 | 27 | 1438 | 0.0167 | 0.1764 |  |
| gaming | 592 | 10 | 516 | 0.0194 | 0.0633 |  |
| retail | 2027 | 33 | 1751 | 0.0183 | 0.2148 |  |
| services | 662 | 15 | 570 | 0.0263 | 0.0699 |  |
| subscription | 1258 | 17 | 1055 | 0.0161 | 0.1294 |  |
| travel | 847 | 10 | 699 | 0.0143 | 0.0857 |  |

### By country_mismatch
| subgroup | test_rows | positives | queued | precision_at_queued | queue_share | sparse |
| :-- | --: | --: | --: | --: | --: | :--: |
| 0 | 2341 | 21 | 1723 | 0.0116 | 0.2114 |  |
| 1 | 5811 | 110 | 5271 | 0.0203 | 0.6466 |  |

## Intended use
A synthetic benchmark. Ranks transactions for human review only.
Does not certify calibration, fairness or production readiness.
