---
name: ui-session-intelligence
description: Extract useful patterns from consented replay and session aggregates.
---

# ui-session-intelligence

## Purpose
Extract useful patterns from consented replay and session aggregates. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- A quantitative question about user behaviour needs an answer: "what % of users hit X", "which paths lead to Y", "where does the Z funnel leak".
- Repeated findings from `ui-session-analyser` across many sessions need aggregation into one named pattern.
- A hypothesis from `ui-friction-detection` needs population-level confirmation before shipping a fix.

Do **not** invoke when:
- Sample size is small (< 100 sessions) — route back to `ui-session-analyser` and state the limit.
- The sample is a selected incident set, not a population — selected samples cannot support rates.
- Consent or masking is incomplete on the aggregation source.

## Inputs
- Authorised aggregated telemetry (events, not raw replay) conforming to `schemas/telemetry-event.schema.json`.
- Observation window with explicit start/end.
- Sampling rate configuration from the provider.

## Workflow
1. State the sampling design: what % of users/sessions emit events, which cohorts are over/under-sampled.
2. Build journey graphs or funnels from event sequences. Preserve order. Drop sessions with missing anchor events rather than imputing.
3. Rank recurring friction patterns by combined (frequency × severity × reach). Severity comes from `ui-severity-engine`; do not re-invent.
4. Attach uncertainty: a 95% confidence interval on every rate claim. A rate without an interval is reported as a count, not a rate.
5. Separate correlation from causation. "Users who hit X then abandoned" does not establish X caused abandonment — note the discriminating test needed (A/B, targeted fix with holdout, etc.).
6. Do not expose raw personal content in any output. Aggregate counts, redacted exemplars only.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Session intelligence summary.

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
