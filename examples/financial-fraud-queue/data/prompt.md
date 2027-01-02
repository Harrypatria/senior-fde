# Claude Code implementation prompt — Financial fraud investigation case

Build an end-to-end Clarify workflow for the supplied synthetic card-not-present fraud investigation benchmark. Start with profiling, key and source reconciliation, chronological validation, leakage review, rare-event modelling, calibration, cost-sensitive top-K queue construction, subgroup diagnostics, explainability, deterministic replay, and accessible HTML reporting. Use Python, pandas, NumPy and scikit-learn.

The business decision is a human investigation queue of at most 180 of 12,000 November 2025 transactions. Never automatically decline, block, freeze or otherwise act on a customer or transaction. Optimise expected recoverable loss net of MYR 6 review cost per case and MYR 2 friction cost for each non-fraud case. Recovery assumption is 65% of fraud loss. Compare against doing nothing, random top-K and amount-only top-K.

Use only authorisation-time fields as predictors. Use historical `confirmed_fraud` solely as the supervised target. Exclude `fraud_loss_amount`, chargeback timestamps, investigation results and all post-authorisation information from the feature matrix. Use `event_month` for chronological splitting only, never as a predictor. The participant package contains no hidden labels; do not fabricate them. If the evaluator package is available to the facilitator, keep it private and never copy its hidden outcomes or answer card into participant deliverables.

Required outputs: investigation_queue.csv (<=180 rows, one per transaction, stable replay key fraud-review:2025-11:<transaction_id>), not_selected_summary.csv, model_card.md, decision_report.html, run_manifest.json. Include calibrated probability, expected value, ranked reason codes and source provenance. Report PR-AUC and calibration on the historical validation set, plus precision at selected K, fraud count/loss recall, temporal stability and subgroup metrics with uncertainty and sample sizes. Accuracy alone is not acceptable.

Run `python validate_case.py`, then test evaluator submission logic only in the evaluator environment. Do not claim production readiness, regulatory compliance or fairness certification.
