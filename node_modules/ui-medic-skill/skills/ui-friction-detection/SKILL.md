---
name: ui-friction-detection
description: Identify repeated effort and journey friction.
---

# ui-friction-detection

## Purpose
Identify repeated effort and journey friction. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- Funnel analysis shows a step with abnormal drop or dwell time and the cause is behavioural, not technical.
- Repeated-action telemetry (form resubmits, validation retry loops, back-navigation after submit) exceeds baseline for the route.
- Users report the product "feels hard" and specific friction signals need to be confirmed.

Do **not** invoke when:
- The problem is a hard error (500, uncaught exception) — that is a bug, not friction; route to the appropriate audit.
- Sample is too small to beat noise (< 100 sessions on the step) — raise sample or defer.

## Inputs
- Telemetry per `schemas/telemetry-event.schema.json` for the funnel step.
- Baseline rate for each signal (what's "normal" for this product on this route).
- Observation window and sampling rate.

## Workflow
1. Enumerate signals present on the step: repeated form submits, validation error loops, abandonment, back-navigation after submit, long dwell with no progress, slow feedback (click → effect > acknowledgement budget).
2. For each signal, compute: rate = events_matching / sessions_at_step. Compare against baseline.
3. A signal above baseline is a **candidate**, not a defect. Require contextual corroboration: does it coincide with a deploy, a browser class, a locale, a specific input value, a slow endpoint?
4. State the denominator and observation window on every number. "27% of 1,842 checkout sessions in the last 7 days hit the CVV validation loop ≥ 2 times" is a friction claim; "many users struggle" is not.
5. Rank candidates by (rate × impact on downstream conversion). Hand the top candidates to `ui-session-analyser` for qualitative reconstruction and to `ui-root-cause` for mechanism.
6. Note the discriminating test that would confirm friction is the cause of downstream drop (holdout fix, A/B test, targeted repair).

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Friction clusters and impact.

Include:
- Scope and evidence source.
- Method and coverage.
- Findings with stable IDs and P0–P3 severity where a defect exists.
- Confidence and rationale, separate from severity.
- Route/component/environment.
- User impact and business impact where supportable.
- Reproduction steps or reason reproduction is unavailable.
- Recommended next action and verification criteria.
- Limitations and unknowns.

Use `schemas/finding.schema.json` for defects and `schemas/quality-report.schema.json` for an overall report. Do not fabricate values to fill optional fields.

## Decision rules
- A symptom is not automatically a root cause.
- A heuristic is a candidate, not proof.
- Do not call a check passed unless it was run.
- Do not turn missing data into a zero or a perfect score.
- Avoid duplicate findings; link related evidence to one canonical issue where appropriate.
- Escalate security, privacy, data-loss and critical-journey risks.
- Respect user approval boundaries for source edits and production actions.

## Failure modes and mitigations
- **Insufficient access:** return a bounded result and request the minimum additional access.
- **Unreliable evidence:** repeat under controlled conditions or mark inconclusive.
- **Ambiguous expected behaviour:** ask for acceptance criteria or provide alternative interpretations.
- **Dynamic/flaky target:** capture environment, wait strategy and repeated-run variance.
- **Sensitive data exposure:** stop capture, redact evidence and report the privacy concern.
- **Tool unavailable:** describe the intended check and mark it `BLOCKED` or `NOT_RUN`; never simulate a tool result.

## Acceptance criteria
- Output is traceable to actual evidence.
- Claims do not exceed available access or sample coverage.
- Findings are reproducible or explicitly marked non-reproducible.
- Severity, confidence and impact are independently reasoned.
- Recommended action is specific and testable.
- No unauthorised state-changing action was performed.

## Related skills
Coordinate with `ui-context-discovery`, `ui-severity-engine`, `ui-root-cause`, `ui-regression-test` and the orchestrator when relevant.
