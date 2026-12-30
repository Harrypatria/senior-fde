# Evaluator answer card (withhold from participant until requested)

## Scenario policy and commercial assumptions
- Scoring date: 31 January 2026.
- Decision month: February 2026.
- Monthly retention budget: **MYR 18,000**.
- Contact channel cost: MYR 3 per attempted contact, in addition to offer cost.
- Retention horizon: 3 months.
- Use contribution margin, not revenue, as the economic value basis.
- For a retained customer, approximate saved contribution margin over the horizon as `3 × monthly_contribution_margin_myr`.
- Offer cost is the catalogue `operator_cost_myr`; include contact cost in the decision economics.
- Exclude customers with `marketing_consent=false`, `vulnerability_flag=true`, or `open_complaint_flag=true`.
- Route network-driven cases with `network_outage_minutes_30d >= 100` to the service-action queue; do not offer a discount as the primary intervention.
- No company name or real operator identity should be introduced.

## Historical experiment details
- The experiment contains 13,571 eligible customer-month observations from August–November 2025.
- Assignment was randomized at approximately 50/50 within the eligible customer-month population; treatment assignments were split across O10/O15/O25.
- `observed_churn_next_30d` is the observed synthetic outcome for the assigned arm. `CONTROL` rows represent no offer/contact.
- Repeated customer IDs occur across months. Account for within-customer dependence when estimating uncertainty.
- The experiment is synthetic and is not evidence about any real operator or market.

## Model and decision expectations
- Churn prediction estimates baseline risk under no offer.
- Retention targeting estimates incremental effect of a specific offer relative to no offer.
- Prefer randomized experiment evidence for uplift. If sample size / overlap is insufficient, use conservative estimates and label uncertainty.
- A high-risk customer with near-zero or negative uplift should not automatically be contacted.
- A customer whose offer-induced contact effect is negative should be left alone.
- Choose the offer with highest expected net contribution, not the largest discount.
- Expected net contribution per contact can be represented as:
  `P(retained because of offer) × 3 × monthly contribution margin − offer cost − MYR 3 contact cost`.
- A conservative policy can require positive expected net contribution and a minimum uplift confidence threshold.
- Budget must include contact and offer costs; never exceed MYR 18,000.
- Do not use hidden potential outcome columns during model fitting or participant decisions.

## Hidden evaluation truth
`hidden/scoring_potential_outcomes.csv` provides potential outcomes under no offer and each offer for the held-out February 2026 month. It is for evaluator scoring only.
- `churn_without_offer`, `churn_with_O10`, `churn_with_O15`, `churn_with_O25` are simulated binary potential outcomes.
- Probability columns expose the simulator's expected probabilities for evaluator diagnostics only.
- `contact_harm_segment` and `network_repair_priority` are hidden diagnostic labels.
