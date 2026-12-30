# Handoff - Telco Churn Retention

## What this is
A synthetic benchmark for a fictional mobile and broadband operator in an
anonymised Asian-market setting. MYR is illustrative. The system supports
**human review of a prioritised retention contact list**. It never approves,
denies, or sends a contact; the Streamlit UI is read-only.

## How to run
```bash
cd examples/telco-churn-retention
pip install -r mvp/requirements.txt
python -m examples.telco-churn-retention.mvp.run
streamlit run mvp/app.py
```

The MVP writes six deliverables to `mvp/out/`:
- `call_list.csv` - one row per recommended contact with `replay_key`
- `service_action_queue.csv` - network-driven cases for service remediation
- `excluded_customers.csv` - policy exclusions with reason codes
- `model_card.md` - target, features, validation, uplift, limitations
- `decision_report.html` - lightweight business summary
- `run_manifest.json` - seeds, versions, input + output sha256 hashes

## Boundaries
- `mvp/` reads only `data/`. It never opens anything under `evaluation/`.
- `scripts/verify_ola.py` is the only cross-boundary reader.
- Evaluator-only files (`evaluation/hidden/`, `evaluation/ANSWER_CARD.md`,
  `evaluation/score_submission.py`) are kept out of model training and
  participant decisions.

## What the pipeline does, step by step
1. **SYS-08 normalise** usage GB -> MB (unit change mid-2025).
2. **SYS-01 eligibility** - exclude `marketing_consent=False`, `vulnerability_flag=True`,
   `open_complaint_flag=True`.
3. **SYS-02 network router** - route `network_outage_minutes_30d >= 100` to service queue.
4. **SYS-03 classifier** - time-held split (train Jan-Sep, test Oct-Nov 2025)
   LogisticRegression on an explicit feature allowlist. Post-decision
   fields are enforced by name. See `scripts/bakeoff.py` for the model
   comparison (LR beats five tree-based candidates on this low-signal data).
5. **SYS-04 uplift** - segment-level ATE from the randomised experiment with
   customer-level bootstrap 95% CI; marks a cell inconclusive when CI covers 0.
6. **SYS-05 selector** - greedy `expected_net > 0` under MYR 18,000 budget.
7. **SYS-06 replay key** - `sha256(customer_id | scoring_date | offer_id)[:16]`.
8. **SYS-07 manifest** - input and output sha256, seed, sklearn version.

## Honest result
On the bundled synthetic data the current configuration selects **0 contacts**.
Every (customer, offer) pair has `expected_net <= 0` once offer and contact
costs are subtracted. This is the correct behaviour under the brief's own
guidance ("A high-risk customer with near-zero or negative uplift should not
automatically be contacted"), and the empty call list is explicitly the signal
to retention operations that this budget should not be spent on these offers
for this scoring month. The classifier, uplift estimator, policy gates and
network routing all still run and are reported.

## What a build without the spec gate would have done
- Modelled churn with any convenient feature set (likely including
  `final_account_status` or `contract_end_month_index`), inflating AUC via
  leakage.
- Flooded 500+ contacts chasing high baseline churn, ignoring treatment
  responsiveness and budget.
- Discounted customers whose primary issue is a network outage, instead of
  routing them for service remediation.
- Produced a non-reproducible run with no manifest.

## Follow-up work
- Personalised uplift via T-learner or S-learner to improve the economics of
  the top-risk cohort.
- Segment-specific margin modelling to let the selector weight by horizon
  revenue rather than one flat 3-month margin product.
- A durable `scripts/repro_race.py` style unit test for the selector's
  determinism.
