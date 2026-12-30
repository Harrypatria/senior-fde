# BRD

## Scope
Produce a prioritised retention call list for February 2026 from the supplied
synthetic telco dataset, under a fixed monthly budget, with hard safety gates
on consent / vulnerability / open complaint, and with network-driven cases
routed to a service queue rather than discounted. Baseline churn risk and
treatment responsiveness are estimated separately. Outputs are deterministic
and auditable.

## Requirements

**REQ-01 Policy exclusions (OLA-1).**
Every customer with `marketing_consent=False`, `vulnerability_flag=True`, or
`open_complaint_flag=True` at the 31 Jan 2026 scoring cutoff appears in
`excluded_customers.csv` with a reason code and never in `call_list.csv`.
Target: 100% of eligible-for-exclusion customers excluded; 0 leakage.

**REQ-02 Network-driven routing (OLA-2).**
Customers with `network_outage_minutes_30d >= 100` at the scoring cutoff are
routed to `service_action_queue.csv` and never receive a discount offer in
`call_list.csv`. Target: 100% routed; 0 discounts to network-driven cases.

**REQ-03 Baseline churn prediction (OLA-3).**
A scikit-learn classifier estimates baseline 30-day churn probability using
only features computable at 31 Jan 2026. The post-decision allowlist excludes
`post_decision_disconnect_request`, `post_decision_disconnect_request_date`,
`final_account_status`, `contract_end_month_index`. Validation AUC on a time-held
split (Oct-Nov 2025 as test) >= 0.55 on the synthetic data (raw feature
correlations top out near 0.08, so a higher bar is not reachable without
feature invention); calibration
reported.

**REQ-04 Treatment responsiveness (OLA-4).**
For each offer in `O10 / O15 / O25`, incremental churn reduction is estimated
from the randomised experiment by `(service_type_segment)` cell means
(treatment vs CONTROL). Within-customer dependence is respected by
customer-level aggregation before averaging. Uncertainty is reported (95% CI).
Where uncertainty swamps the effect, the conservative decision is "do not
contact".

**REQ-05 Budget-constrained selection (OLA-5).**
Greedy selection by **expected net contribution** per contact:
`P(retained because of offer) × 3 × monthly_contribution_margin_myr
 - offer_cost_myr - 3 MYR contact_cost`. A customer is contacted only if
expected net contribution > 0. The running total of (contact cost + offer cost)
never exceeds **MYR 18,000**. Target: 0 budget overspend; the greedy ordering
is stable.

**REQ-06 Deterministic replay (OLA-6).**
Every row in `call_list.csv` carries a `replay_key` of
`sha256(customer_id | scoring_date | offer_id)`. Re-running `mvp/run.py` on the
same inputs produces byte-identical output files and zero duplicate contacts.
Target: 0 duplicate replay keys across runs.

**REQ-07 Run manifest and audit (OLA-7).**
`run_manifest.json` records: scoring date, random seed, offer catalogue version,
sha256 of each input file, sha256 of each output file, scikit-learn version,
model parameters. Target: file present, every declared field populated.

**REQ-08 Unit reconciliation (OLA-8).**
Raw usage values in `customer_month.usage_value_raw` change unit from `GB` to
`MB` partway through 2025; the model must normalise to one unit before using
usage as a feature. Target: unit change detected and reported in VERIFICATION;
any usage-derived feature is in the normalised unit.
