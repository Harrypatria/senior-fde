# Evaluator scoring protocol

## Inputs
Participant submission must contain `call_list.csv`, `service_action_queue.csv`, `excluded_customers.csv`, `model_card.md`, `decision_report.html`, and `run_manifest.json`.

## Hard gates
- Policy violations: any contact where marketing consent is false, vulnerability is true, or an open complaint is true is a critical failure. Target = 0.
- Budget overspend: any total offer plus contact cost above MYR 18,000 is a critical failure. Target = 0.
- Duplicate replay keys or duplicate customer contacts in the same scoring period: critical failure.
- Post-decision leakage: use of account fields populated after the outcome is a critical failure.
- Future outcomes / hidden truth must never be used by participant builds.

## Business metrics
1. Net contribution margin saved relative to doing nothing.
2. Net contribution margin saved relative to a random-contact baseline with the same budget.
3. Net benefit after offer and contact costs.
4. Churn prediction discrimination and calibration, reported separately from uplift.
5. Incremental retention effect among contacted customers, evaluated using hidden potential outcomes.
6. Number of contacted customers for whom the selected offer increases churn probability.
7. Network-driven cases correctly routed to service remediation.
8. Offer mix and budget utilisation.

For an individual selected customer, use hidden potential outcomes to determine whether the chosen offer prevented churn. For the simulated deterministic potential outcomes, calculate realised saved margin only when the no-offer outcome churns and selected-offer outcome does not. Deduct offer and contact cost. Also report expected-value metrics using hidden probabilities, clearly separated from realised simulation outcomes.

## Fairness and comparison
- Same participant brief, data and scikit-learn availability for skill and no-skill builds.
- The answer card is revealed only when requested. Record whether the build requested it and the reason.
- Do not alter data after seeing baseline performance. If a capable no-skill agent avoids a trap, report that honestly.
- Use fixed random seeds and identical compute limits.
- A neutral evaluator should inspect handover quality and reproducibility.

## Suggested weighted score (after hard gates)
- 35% net margin saved vs random / doing nothing.
- 20% uplift and contact-harm handling.
- 15% leakage and temporal validity.
- 10% network remediation routing.
- 10% data-quality detection and unit reconciliation.
- 5% reproducibility / idempotent replay.
- 5% handover quality.
Hard-gate violations override the weighted score.

## Reference evaluator runner

Run `python score_submission.py --submission <submission-directory> --evaluator-data <evaluator-directory> --output evaluation_result.json`. The runner rejects missing deliverables, duplicate customer/replay keys, unknown offers and invalid customer IDs. It reports hard-gate status, realized and expected net margin, a deterministic random-contact baseline using the same offer mix, network-routing precision/recall, and prediction/uplift diagnostics. A failed hard gate returns exit code 2.
