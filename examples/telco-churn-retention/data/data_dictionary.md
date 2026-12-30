# Data dictionary

All records are synthetic. Customer identifiers are fictional. The scenario uses MYR as its illustrative currency; no operator or real legal regime is represented. Dates are ISO 8601.

## Files and grains

| File | Grain | Purpose |
|---|---|---|
| `accounts.csv` | customer | Account, contract and consent attributes; includes deliberate post-decision leakage fields |
| `customer_month.csv` | customer × month | Integrated monthly snapshot, 12 months Jan–Dec 2025 |
| `historical_training.csv` | customer × month | Jan–Nov 2025 snapshots with synthetic `churn_next_30d` labels |
| `billing.csv` | customer × month | Billing source extract reconciled to integrated monthly fields |
| `support.csv` | customer × month | Rolling support/complaint measures and open complaint state |
| `network.csv` | customer × month | Network outage minutes and incident counts |
| `historical_offer_experiment.csv` | eligible customer × month for Aug–Nov 2025 | Randomised treatment/control assignment and observed synthetic 30-day churn outcome |
| `offer_catalogue.csv` | offer | Offer discount, duration and operator cost |
| `scoring_snapshot.csv` | customer | 31 Jan 2026 scoring view based on latest available 31 Dec 2025 snapshot |

## Key fields

- `marketing_consent`: fictional operational permission flag. False means no marketing contact.
- `vulnerability_flag`: fictional safeguard flag. True means no automated retention offer; route to human review under the answer-card policy.
- `open_complaint_flag`: true means no marketing offer while complaint is open.
- `network_outage_minutes_30d`: recent outage burden; the answer card sets the remediation routing threshold.
- `usage_value_raw`, `usage_unit`: usage value with declared unit. Jan–Jun is GB; Jul–Dec is MB. Convert before comparing.
- `snapshot_available_at`: date the snapshot became available. The scoring cutoff is 31 Jan 2026.
- `churn_next_30d`: synthetic historical training label in `historical_training.csv` only.
- `post_decision_disconnect_request`, `post_decision_disconnect_request_date`, `final_account_status`: deliberately populated after the future decision outcome. Never use as predictors.
- `randomised_assignment`: 1 for assigned offer/contact and 0 for control.
- `offer_id`: `CONTROL`, `O10`, `O15` or `O25`.
- `randomisation_probability`: assignment probability, 0.5 in the eligible experiment population.
- `service_type_segment`: descriptive service-type segment; assignment was randomized overall, not stratified by this field.
- `observed_churn_next_30d`: synthetic observed outcome after randomized assignment. This is the experiment outcome for uplift analysis.

## Reconciliation
`billing.csv`, `support.csv` and `network.csv` use the same customer-month keys and are designed to reconcile exactly to the corresponding integrated fields in `customer_month.csv`. `billing_dispute_flag` is included in the integrated snapshot and training/scoring tables.

## Important modelling notes
- Historical training labels and randomized experiment outcomes are distinct targets with distinct purposes.
- The experiment is limited to customers eligible for marketing contact at the historical snapshot. Do not generalise effects to excluded groups.
- Customers recur across experiment months. Use customer-clustered uncertainty estimates or otherwise account for repeated observations.
- Experiment outcomes are synthetic and should not be presented as real causal evidence.
