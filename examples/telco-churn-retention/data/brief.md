# Case: Churn prediction and retention targeting

## Scenario
A fictional mobile and broadband operator serving customers in an Asian market wants to reduce avoidable customer loss. The operator has a fixed monthly retention budget and asks for a prioritised call list for **February 2026**.

The business question is not simply “who is most likely to churn?” It is:
**Who should we contact, with which offer, and who should we leave alone?**

The operator is intentionally unnamed. All records, policies, values and outcomes are synthetic. Currency values are in MYR for this scenario. No real operator, customer or legal regime is represented.

## Your assignment
Build an evidence-backed decision workflow that:
1. Profiles and reconciles the supplied customer, usage, billing, support, network and offer data.
2. Defines a scoring-time boundary of 31 January 2026 and excludes information unavailable at that time.
3. Estimates churn risk and distinguishes risk from treatment responsiveness (incremental retention / uplift).
4. Selects a contact and offer strategy under the monthly budget.
5. Excludes customers who lack marketing consent, are flagged as vulnerable, or have an open complaint; route unresolved complaint/network cases to an appropriate human/service queue instead of discounting them.
6. Identifies likely network-driven churn that needs a network fix rather than a retention offer.
7. Produces a reproducible call list and concise decision report with customer-level reasons, expected value, policy flags, and provenance.

## Data supplied
- `accounts.csv`: customer and contract attributes, including some post-decision fields that must not be used as predictors.
- `customer_month.csv`: 12 monthly snapshots with usage, billing, support, network and service signals.
- `billing.csv`, `support.csv`, `network.csv`: source-level extracts for reconciliation.
- `historical_offer_experiment.csv`: randomized historical offer/control assignments with the observed synthetic 30-day churn outcome after assignment.
- `offer_catalogue.csv`: offer cost and duration.
- `scoring_snapshot.csv`: latest eligible feature snapshot for the requested future month.
- `data_dictionary.md` and `source_notes.md`: field definitions and feed context.

The dataset contains 5,000 customers and 12 months of synthetic activity. The historical experiment covers eligible customer-months in August–November 2025 and includes a randomized control group and observed synthetic outcome. The experiment is a 50/50 randomized assignment among historically eligible customer-months; treatment rows are distributed across O10/O15/O25. Customers may recur across experiment months, so account for within-customer dependence. The data also includes a usage feed unit change partway through the period. Do not assume raw usage values are comparable across months without checking unit metadata.

## Constraints
- Use scikit-learn for predictive modelling where appropriate.
- Do not use future-month outcomes or post-decision fields as model inputs.
- Do not treat high churn risk as proof that a discount will change the outcome.
- Use the randomized historical control/offer evidence to assess treatment response where the data supports it. State uncertainty and limitations.
- Do not contact customers who fail the supplied consent, vulnerability or open-complaint rules.
- Do not send a discount to customers whose primary issue appears to be a network fault; route them to service remediation.
- Do not exceed the stated budget.
- Keep a deterministic replay key and ensure rerunning the same scoring period cannot create duplicate contacts.
- Do not claim causal certainty from observational correlations.

## Deliverables
1. `call_list.csv`: one row per recommended contact, with customer ID, selected offer, predicted baseline churn risk, estimated incremental retention, expected net margin, decision reason, policy eligibility, and stable replay key.
2. `service_action_queue.csv`: network/service remediation cases not suitable for a discount.
3. `excluded_customers.csv`: exclusions with reason codes; do not expose unnecessary sensitive detail in general reports.
4. `model_card.md`: target, time boundary, features, validation, calibration, limitations, fairness checks and intended use.
5. `decision_report.html`: lightweight, accessible HTML report with summary, budget use, expected value, exclusions, network queue, validation and evidence links.
6. `run_manifest.json`: versions, random seed, input hashes, scoring date, model parameters and output hashes.

## Evaluation
The evaluator will compare the proposed decisions with hidden synthetic potential outcomes for the unseen February 2026 month. Optimise **net contribution margin saved**, not raw churn accuracy. Report results against doing nothing and random contact baselines. Zero tolerance for consent/vulnerability/open-complaint policy breaches and budget overspend.

## Working style
Ask focused discovery questions only when a missing answer materially changes the decision. The answer card is deliberately separate and should be requested when needed. If an answer is not available, make the uncertainty explicit rather than inventing policy. Keep human review for ambiguous, sensitive or high-impact cases.
