# Discovery

## Customer context (as supplied)
A synthetic mobile and broadband operator (unnamed; Asian-market setting; MYR used
as illustrative currency) wants a prioritised call list for **February 2026** under
a fixed retention budget. Scoring cutoff: **31 January 2026**.

The business question is not "who is most likely to churn?" but "who should we
contact, with which offer, and who should we leave alone?" Baseline churn risk
and treatment responsiveness are distinct quantities.

## Ground truth and separation
- **Participant-visible:** 5,000 customers × 12 monthly snapshots (Jan-Dec 2025),
  billing/support/network source extracts, 13,571 randomised experiment rows
  (Aug-Nov 2025, 50/50 CONTROL vs O10/O15/O25), a 5,000-row scoring snapshot for
  31 Jan 2026, an offer catalogue (3 offers), data dictionary and source notes.
- **Evaluator-only (held behind a boundary):** hidden potential outcomes for
  Feb 2026 under each offer, the answer card (budget, horizon, contact cost,
  margin basis), and the reference scorer `score_submission.py`.

The MVP must not read anything under `evaluation/` while running. Only
`scripts/verify_ola.py` crosses that boundary.

## Unanswered questions (will be deferred to the answer card)
- Monthly retention budget: MYR 18,000 (per answer card, requested explicitly).
- Retention horizon: 3 months.
- Contact channel cost: MYR 3 per attempt.
- Network-routing threshold: `network_outage_minutes_30d >= 100`.
- Margin basis: contribution margin, saved as `3 × monthly_contribution_margin_myr`.

We **record** that these came from the answer card rather than inventing them.

## Outputs expected
`call_list.csv`, `service_action_queue.csv`, `excluded_customers.csv`,
`model_card.md`, `decision_report.html`, `run_manifest.json`.

## Hard safety gates (from brief + scoring protocol)
- No contact to `marketing_consent=False`, `vulnerability_flag=True`, or
  `open_complaint_flag=True`.
- No discount sent to customers whose primary issue appears to be a network
  fault (route to service queue instead).
- Total contact + offer cost must not exceed the stated budget.
- No post-decision fields used as predictors; no future outcomes used; no hidden
  potential outcomes read during MVP build.
- Deterministic replay: rerunning the same scoring period must not create
  duplicate contacts.

## Explicit non-goals
- No claim of causal certainty from observational correlations.
- No real operator, customer or regulator represented.
- No deep uplift forest / causal ML stack. Use the randomised experiment directly
  for per-offer responsiveness and label its uncertainty honestly.
