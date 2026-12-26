---
name: ui-telemetry-correlation
description: Correlate browser, product analytics and backend signals.
---

# ui-telemetry-correlation

## Purpose
Correlate browser, product analytics and backend signals. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- A frontend event needs to be tied to a backend trace, API error, or deploy marker.
- A CWV regression needs to be joined with a deploy or a feature flag release.
- Two telemetry sources (e.g., PostHog events + Sentry errors) describe the same user interaction and need one timeline.

Do **not** invoke when:
- The two sources share no stable join key (no correlation_id, no interaction_id, no request_id, no exact timestamp). Note the gap and route to `ui-behaviour-instrumentation` to add the key.
- Sampling on one side is unknown — correlation across unknown-sampled streams is unsafe.

## Inputs
- Two or more telemetry sources.
- The join key available on each (`correlation_id` or `interaction_id` on the client; `trace_id` or `request_id` on the server).
- Clock-skew bound for each source, or NTP guarantee.

## Workflow
1. State the join key and its coverage on each side (what % of events carry it).
2. Join on the key within the allowed timestamp window (default ±2 s for clock skew). A join with a > 2 s gap is weak — mark it.
3. Account for sampling: a frontend event at 10% sample joined with backend at 100% recovers only 10% of the joined rows; state the achievable n.
4. Account for missing spans: a trace that lost its backend span is still useful on the frontend side but cannot settle a backend question.
5. Correlation ≠ causation. Temporal coincidence with a deploy is a hypothesis, not a conclusion. Require a discriminating test (roll back deploy, feature-flag off, or targeted reproduction).
6. Output a joined timeline with explicit source labels on every row. Never present correlated data as if it came from one system.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Cross-layer correlation graph.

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
