# Claude Code implementation prompt — Telecom churn and retention case

You are working in the Clarify repository. Your task is to integrate and finalise a new end-to-end benchmark case: **telecom churn prediction and retention targeting**. This is a combined case: predict baseline churn risk AND decide whether a retention action is likely to improve the outcome, which offer to use, or whether to leave the customer alone / route a service issue.

## Non-negotiable scenario constraints
- Use the synthetic Asian-market scenario in `cases/telecom-churn-retention/`; the operator must remain unnamed. Do not invent or introduce a company brand.
- The distributed data use MYR and fictional policy. Do not convert the exercise into legal advice or claim compliance with a named country's laws.
- Use scikit-learn for baseline predictive modelling and calibration where appropriate.
- Keep participant data and evaluator-only answer card / potential outcomes strictly separated.
- Do not expose hidden truth or the answer card in participant-facing skills, agent prompts, examples, logs, reports or generated manifests.
- Do not use post-decision account fields or future outcomes as model features.
- Optimise incremental contribution margin, not raw churn accuracy.
- Enforce zero contact for no-consent, vulnerable, or open-complaint customers.
- Route network-led cases to a service remediation queue rather than discounting.
- Respect the fixed monthly budget and make replay idempotent.

## Phase 1 — inspect and plan
1. Read the root `README.md`, `AGENTS.md`, `prompt.md`, `clarify-manifest.json`, the seven core skills, journey agents, orchestration agents, schemas, evaluation docs, and Senior FDE integration.
2. Inspect the complete participant track in `cases/telecom-churn-retention/`. If the evaluator ZIP has been separately extracted and its location is provided, inspect it only for evaluator implementation. If it is not available, do not invent hidden truth or answer-card contents; ask for the evaluator package path before changing evaluator-specific logic.
3. Produce a gap analysis mapping each issue to a skill, agent, schema, test and deliverable. Do not overwrite unrelated cases.
4. Confirm all data grains, join keys, time boundaries, target definitions, data availability timestamps, source-unit metadata and policy fields.

## Phase 2 — implement the analytical workflow
Implement a reproducible pipeline with these explicit stages:
1. **Frame:** define the decision month, scoring timestamp, retention objective, budget, intervention options and success metrics. Ask for missing commercial or policy facts instead of guessing.
2. **Ingest:** validate schemas, row counts, key uniqueness, referential integrity, date parsing, nulls and source freshness. Preserve source-level data and provenance.
3. **Profile:** identify the GB-to-MB usage feed unit shift from July 2025, detect distribution discontinuity, normalise to a canonical unit and document the transformation.
4. **Leakage audit:** detect and block `post_decision_disconnect_request`, `post_decision_disconnect_request_date`, `final_account_status`, any post-cutoff field, and future target values from features. Build a feature availability registry as of 31 Jan 2026. The frozen participant snapshot deliberately contains these post-decision account fields as traps; do not remove them from the source, but explicitly exclude them from features.
5. **Explore:** inspect churn patterns, outage clusters, complaint/billing signals, segment stability, treatment assignment, overlap and experiment balance. Avoid causal claims from correlation.
6. **Model churn:** train a scikit-learn baseline on historical customer-month records Jan–Nov 2025, use time-aware validation, prevent customer/time leakage, compare a simple baseline with a tree-based model, and report discrimination plus calibration. Do not train on December scoring snapshot labels.
7. **Estimate uplift:** distinguish risk from persuadability. Use `historical_offer_experiment.csv`, which includes randomized assignment and `observed_churn_next_30d` for 13,571 eligible customer-month observations (approximately 50/50 control/treatment). Treatment arms are O10/O15/O25. Assignment was randomized overall, not stratified by `service_type_segment`. Customers recur across months, so use customer-clustered uncertainty or another defensible repeated-measures method. Start with transparent treatment/control comparisons by offer and segment, confidence intervals and overlap checks. If data is insufficient for a credible individualized uplift model, state that limitation and use a conservative, transparent rule rather than fabricating precision.
8. **Decide:** calculate expected incremental retained customers and expected net contribution by customer/offer. Include offer cost and contact cost. Compare offer candidates and no-contact. Select a call list under the budget using a documented objective.
9. **Guardrails:** enforce consent, vulnerability and open-complaint exclusions before ranking or export. Route outage-led cases to service remediation. Flag negative or uncertain treatment response for no-contact/human review.
10. **Deliver:** produce the required CSVs, model card, accessible HTML report, evidence/provenance links and run manifest with hashes, seeds, versions and time boundary.

## Phase 3 — integrate Clarify skills and agents
Update the relevant skills and agents so they handle this case without hard-coding telecom assumptions into generic workflows:
- `ingest`: multi-source joins, temporal metadata and source validation.
- `profile`: unit changes, distribution shifts, missingness and data-quality stop conditions.
- `explore`: churn vs uplift distinction, segment diagnostics, randomized experiment checks.
- `test`: time-aware validation, leakage checks, calibration, uplift diagnostics, budget and policy tests.
- `model`: scikit-learn pipelines, baselines, calibration, treatment-effect caveats and model card.
- `explain`: customer-level reasons, uncertainty, decision trace and stakeholder-readable explanation.
- `verify`: policy invariants, temporal integrity, budget, replay idempotency and output contract.
- Journey agents: `frame`, `context`, `guide`, `repair`, `method`, `review`, `decide`, `source`, `coach`, `deliver` should support question discovery, data repair preview, method choice, independent review, human escalation and handover.
- Evaluation agents: add a neutral benchmark runner that compares no-skill and skill-enabled builds on identical inputs, without leaking answer-card or hidden truth.

## Phase 4 — tests to add and run
Before modelling, run `python validate_case.py` in the participant package. It should pass 15 data and consistency checks. Confirm exact reconciliation across billing, support and network extracts. The evaluator-only `generate_historical_experiment.py` must reproduce the distributed experiment exactly; never place that generator or its mechanism in participant-facing files. Run the evaluator's `python -m unittest -v test_score_submission.py` suite when the evaluator package is available.\n\nAdd automated tests for:
- 5,000 unique customer IDs and expected 12-month coverage.
- Referential integrity across all customer-month source tables.
- Correct conversion of GB and MB feed values to a canonical GB field.
- Detection of usage unit shift at July 2025.
- Rejection of post-decision and future fields from the model feature matrix.
- Time-aware train/validation split and no December target leakage.
- Experiment assignment balance and control-group availability.
- Consent, vulnerability and open-complaint hard exclusions.
- Network-remediation routing threshold.
- Negative treatment effect / contact-harm handling.
- Budget never exceeded.
- One customer contacted at most once per scoring month.
- Stable replay keys and idempotent reruns.
- No hidden evaluator files copied into participant output.
- Output schema, HTML accessibility basics and run-manifest hashes.
- Deterministic results for a fixed seed.

Run all relevant Python and Rust checks available in the repository. For Rust: `cargo fmt --all -- --check`, `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace --all-targets`, `cargo test --workspace --doc`, and `cargo build --workspace --all-targets`. Do not claim a command passed unless it actually ran and returned success. If toolchain or network prevents execution, record exact blocker and provide commands for local CI.

## Phase 5 — fair evaluation
Build two tracks:
- **Participant track:** only `participant/` data and brief; answer card can be requested and revealed by evaluator after the request.
- **Evaluator track:** answer card, hidden potential outcomes, scoring protocol and benchmark controls.

Ensure both no-skill and skill-enabled systems receive the same brief, participant data, model/library availability and compute/time budget. The evaluator must not tune the dataset after seeing baseline performance. If the no-skill system discovers a trap, report that honestly.

Score hard gates first:
1. zero policy violations,
2. zero budget overspend,
3. zero duplicate contacts,
4. zero temporal leakage.

Then score net contribution margin vs doing nothing and random contact, uplift/contact-harm handling, network remediation, unit-shift detection, reproducibility and handover quality. Keep prediction accuracy separate from business value.

## Phase 6 — Senior FDE interoperability
Use `integrations/senior-fde/` as a coordination layer, not as a replacement for Clarify's analytical workflow. Map discovery, specification, implementation, verification and handoff to the relevant Clarify skills/agents. Keep host-neutral tool contracts. Do not assume one vendor-specific model API. Define adapters for Claude Code, Codex, Cursor, Gemini CLI, OpenCode and GitHub Copilot only where the host's supported conventions are known; document capability differences and fallback behaviour.

## Phase 7 — finalisation and release
1. Update case docs, skills, agent instructions, schemas, examples, tests and evaluation docs. Preserve the participant/evaluator boundary and the anonymised operator identity.
2. Update root `README.md`, `CHANGELOG.md` and `VALIDATION_REPORT.md`.
3. Add a case-specific README and clear participant/evaluator separation.
4. Produce fresh participant and evaluator ZIPs plus an updated Clarify repository ZIP.
5. Include SHA-256 checksums and file inventories.
6. Run repository validation, data validation, test suite, format, lint and build.
7. Inspect ZIP contents and run `unzip -t`.
8. Provide a concise final report listing actual commands, pass/fail/blocked status, files changed and remaining limitations.

## Acceptance criteria
The case is complete only when a reviewer can:
- run the participant task without seeing answer card or hidden truth;
- reproduce ingestion, unit correction, leakage checks, modelling, offer decision and report generation;
- verify every contact against policy and budget;
- replay the same run without duplicate contacts;
- compare skill and no-skill results fairly;
- trace decisions to source records and model evidence;
- inspect actual test evidence and know what has not been run.

Do not stop after writing a plan. Implement the working workflow, run the tests, repair failures, and package the final deliverables.
