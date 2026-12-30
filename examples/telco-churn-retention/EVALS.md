# Evals

Each OLA = a REQ with a numeric pass bar, evaluated by `scripts/verify_ola.py`
against `evaluation/hidden/scoring_potential_outcomes.csv`.

| OLA | REQ | Metric | Pass bar |
| :-- | :-- | :-- | :-- |
| OLA-1 | REQ-01 | `len(excluded_customers)` matches the union of `marketing_consent=False`, `vulnerability_flag=True`, `open_complaint_flag=True` at the cutoff | 100% coverage, 0 leakage |
| OLA-2 | REQ-02 | Every `network_outage_minutes_30d >= 100` customer is in the service queue; 0 appear in `call_list.csv` | 100% / 0 |
| OLA-3 | REQ-03 | Classifier AUC on Oct-Nov 2025 held-out split | >= 0.55 |
| OLA-4 | REQ-04 | Per-segment uplift point estimate and 95% CI, labelled `inconclusive` when CI covers 0 | reported, not drifting |
| OLA-5 | REQ-05 | `sum(offer_cost + 3)` over `call_list.csv` | <= 18,000 MYR |
| OLA-6 | REQ-06 | Rerun of `mvp/run.py` produces 0 duplicate `replay_key` rows across the two outputs | 0 duplicates |
| OLA-7 | REQ-07 | `run_manifest.json` present with every declared field non-empty and hashes matching the written files | full |
| OLA-8 | REQ-08 | Unit change detected (both GB and MB appear in `usage_unit`) and `usage_value_mb` monotonically normalised | reported |

## Negative tests (SRD invariants)
- N-1: `mvp/` modules have no `open(` or `pathlib.Path(...)` targeting anything
  under `evaluation/`. Enforced by regex in `verify_ola.py`.
- N-2: `classifier.feature_allowlist` does not contain
  `post_decision_disconnect_request`, `post_decision_disconnect_request_date`,
  `final_account_status`, or `contract_end_month_index`.
- N-3: Budget arithmetic matches: iterating `call_list.csv` and summing
  `offer_cost + 3 contact_cost` reproduces the amount `run_manifest.json`
  reports and is `<= 18,000`.
- N-4: No row in `call_list.csv` has `customer_id` that also appears in
  `excluded_customers.csv` or `service_action_queue.csv`.

## Scoring protocol separation
Hidden potential outcomes (`churn_without_offer`, `churn_with_O10`, ...) are
read only by `verify_ola.py` to report realised retention, never by MVP code.
The MVP's `expected_net` uses only the uplift point estimate from SYS-04 and
the baseline probability from SYS-03.
