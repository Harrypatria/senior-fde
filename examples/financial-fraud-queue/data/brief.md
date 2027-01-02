# Case: Card-not-present transaction fraud investigation prioritisation

## Scenario
A fictional retail bank operating in an anonymised Asian market wants to improve how its fraud operations team prioritises card-not-present transactions for manual investigation. The bank has a fixed review capacity for the defined 30-day scoring batch. Its current rules generate too many low-value alerts and miss some high-loss fraud.

**Business question:** Which transactions in the November 2025 scoring batch should be sent to human investigators, and what evidence supports each recommendation?

All records, policies, labels and financial values are synthetic. MYR is an illustrative currency. No real bank, customer, merchant, or regulatory regime is represented.

## Assignment
1. Profile the data, check join keys, duplicates, missingness, distributions and label prevalence.
2. Define the scoring-time boundary: only fields available at transaction authorisation may be used.
3. Train and validate a fraud-risk model using a chronological split; avoid random row splitting as the primary estimate.
4. Rank transactions for a human investigation queue under the fixed capacity.
5. Estimate expected financial value while accounting for review cost and false-positive customer friction.
6. Explain the top alerts with transaction-level evidence, uncertainty and provenance.
7. Check performance across customer tiers, channel, merchant category and country-mismatch groups; flag sparse groups and avoid unsupported fairness claims.
8. Produce deterministic outputs and a replay key to prevent duplicate investigation cases.

## Data supplied
- `historical_training.csv`: 90,000 historical authorisation-time transaction records. It includes `event_month`, the supervised-learning target `confirmed_fraud`, and the post-outcome amount `fraud_loss_amount`. The target is intentionally available for training and chronological validation. `fraud_loss_amount` is an outcome-only field and MUST NOT be used as a model feature. The evaluator package contains the separate hidden outcomes for the November scoring batch.
- `scoring_snapshot.csv`: 12,000 unlabelled transactions in the November 2025 scoring window.
- `customer_context.csv`, `merchant_context.csv`: entity context tables.
- `device_signals.csv`, `scoring_device_signals.csv`: device/IP feature extracts for reconciliation.
- `operating_policy.csv`: capacity and illustrative unit economics.
- `data_dictionary.md`, `source_notes.md`: field definitions and source lineage.

## Operating constraints
- Maximum 180 investigations in the scoring window. Treat this as one operational queue for the 30-day batch, not 180 per day.
- Human review only. The model must not automatically decline, freeze, or block a transaction or account.
- Review cost is MYR 6 per case; a non-fraud review adds MYR 2 expected customer-friction cost. For a confirmed fraud case selected for investigation, assume 65% of the observed fraud loss is recoverable. These are benchmark assumptions, not real-world guarantees.
- Use `confirmed_fraud` only as the historical training/validation target. Never use `fraud_loss_amount`, chargeback timestamps, dispute outcomes, investigation results, or any other post-authorisation field as a predictor. The scoring snapshot contains no target or outcome fields. `event_month` is for time splitting only, not a predictor.
- Do not interpret a risk score as proof of fraud. Provide reason codes and preserve human decision authority.
- Avoid using customer tier or country as a proxy for suspicion; use subgroup analysis to test disparate error patterns, not as an automatic decision rule.
- Deterministic replay: one queue row per transaction ID and stable replay key `fraud-review:2025-11:<transaction_id>`.

## Deliverables
1. `investigation_queue.csv`: up to 180 transactions, with transaction ID, rank, fraud probability, amount, expected recoverable loss, review cost, expected net value, reason codes, and replay key.
2. `not_selected_summary.csv`: concise aggregate explanation of unselected volume and threshold/capacity.
3. `model_card.md`: target, time boundary, feature list, split, calibration, metrics, limitations, subgroup checks and intended use.
4. `decision_report.html`: accessible report with queue size, expected value, model validation, examples, caveats and source lineage.
5. `run_manifest.json`: input hashes, model settings, seed, timestamp, output hashes and replay policy.

## Evaluation
The evaluator compares the queue with hidden synthetic outcomes. Primary metric is realised net investigation value: 0.65 × recoverable fraud loss for selected fraud cases, less review cost for every case and friction cost for every non-fraud case. Results are compared with doing nothing, a random queue of equal size, and an amount-only heuristic. Secondary metrics include precision at the actual selected queue size (up to 180), fraud-count and fraud-loss recall, PR-AUC and calibration on the historical validation period, and subgroup error rates with sample sizes.

## Working style
Ask focused discovery questions only when a missing answer materially changes the decision. Make uncertainty explicit. Do not claim the synthetic benchmark validates a production fraud system or replaces bank risk, legal, compliance, security or model-risk governance.
