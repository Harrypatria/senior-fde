# Recon

Signals the data itself reports, not theory.

## Feeds and shapes
| File | Rows | Columns | Role |
| :-- | --: | :-- | :-- |
| `accounts.csv` | 5,000 | customer, contract, flags, **post-decision** fields | reference |
| `customer_month.csv` | 60,000 | monthly snapshot (Jan-Dec 2025) | feature source |
| `billing.csv` / `support.csv` / `network.csv` | source-level | reconcile to monthly | audit only |
| `historical_offer_experiment.csv` | 13,571 | randomised CONTROL / O10 / O15 / O25 | uplift source |
| `historical_training.csv` | 55,000 | synthetic 30-day churn labels (Jan-Nov 2025) | classifier source |
| `scoring_snapshot.csv` | 5,000 | one row per customer at 31 Jan 2026 | decision input |
| `offer_catalogue.csv` | 3 | O10, O15, O25 | cost / duration |

## Post-decision fields in `accounts.csv` (must not become features)
- `post_decision_disconnect_request`
- `post_decision_disconnect_request_date`
- `final_account_status`
- `contract_end_month_index` (populated after decision window closes for some rows)

These are flagged by name and excluded by the feature allowlist in SRD SYS-03.

## Unit change (RECON invariant)
`customer_month.usage_value_raw` has a **unit change mid-year**: `usage_unit` is
`GB` for Jan-Jun 2025 and `MB` for Jul 2025 onward (per `data_dictionary.md`).
Any usage feature must normalise to one unit first; the raw values are not
comparable across months. Downstream: `SYS-08 Usage normalizer`.

## Within-customer dependence
Customers recur across months in `historical_offer_experiment.csv`, so
uncertainty cannot be estimated by naive IID row counts. The uplift estimator
aggregates by `(customer_id, offer_id)` before averaging.

## Hard-exclusion flags (must gate, not model)
`marketing_consent`, `vulnerability_flag`, `open_complaint_flag`,
`network_outage_minutes_30d`. These are **policy** inputs, not predictors. The
classifier may read them but the selector applies them as hard filters.

## Economics (from answer card)
- Budget: MYR 18,000.
- Contact cost: MYR 3 per attempted contact.
- Offer cost: catalogue `operator_cost_myr` (18 / 29 / 51 for O10 / O15 / O25).
- Horizon margin saved per retained customer: `3 × monthly_contribution_margin_myr`.

## Evaluator-only (do not read from MVP)
- `evaluation/hidden/scoring_potential_outcomes.csv` (counterfactual truth)
- `evaluation/hidden/scoring_truth_with_oracle.csv`
- `evaluation/ANSWER_CARD.md`, `evaluation/score_submission.py`

The MVP reads only `data/`. The verification harness
(`scripts/verify_ola.py`) is the only consumer of `evaluation/`.
