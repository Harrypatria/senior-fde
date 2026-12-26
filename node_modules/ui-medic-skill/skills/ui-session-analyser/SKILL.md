---
name: ui-session-analyser
description: Analyse authorised session replay samples.
---

# ui-session-analyser

## Purpose
Analyse authorised session replay samples. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- Session replay is available (FullStory, LogRocket, PostHog, Sentry Session Replay) and a production incident needs reconstruction.
- A reported defect reproduces only against real user state and cannot be reached with synthetic steps.
- A funnel step drop needs qualitative evidence to complement the quantitative drop.

Do **not** invoke when:
- Consent for replay was not captured for the sample — the sample is unusable and must be excluded.
- The question can be answered by event telemetry alone (`ui-behaviour-analyser`).
- No PII masking is configured on the replay source.

## Inputs
- Replay provider and access scope.
- Consent and masking configuration on that provider.
- Selection criteria (route, error, funnel step, user cohort) and the known selection bias it introduces.

## Workflow
1. Confirm the sample meets consent and masking policy. If any session in the sample lacks consent, drop it and note the drop in sample size.
2. For each session, extract: entry route, journey steps taken, visible symptoms, console errors, network errors, time on each step, exit cause. Never transcribe raw personal content — summarise behaviourally.
3. Group by symptom, not by user. State the n of sessions in each group.
4. Explicitly state the selection bias: "sessions that hit the `/checkout` 500 error in the last 24h" is not "typical users".
5. Do not infer rates. "4 of 6 sampled sessions hit X" ≠ "67% of users hit X". Rates come from `ui-session-intelligence` over properly sampled aggregates.
6. Hand the pattern to `ui-root-cause` with reproduction steps derived from the session.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Anonymised session patterns.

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
