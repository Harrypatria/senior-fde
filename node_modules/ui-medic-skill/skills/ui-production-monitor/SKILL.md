---
name: ui-production-monitor
description: Inspect authorised production errors and reliability telemetry.
---

# ui-production-monitor

## Purpose
Inspect authorised production errors and reliability telemetry. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- A deploy just landed and a short-window error watch is needed.
- A user report references a production-only symptom and the exception log is the fastest path to a reproduction.
- A `ui-telemetry-correlation` join needs the server-side exception stream.

Do **not** invoke when:
- Only staging/dev data is needed (use the local trace).
- No read-only access is granted — do not request write access.
- Source maps are not uploaded for the release and the stack is unusable — flag the gap and route to the ops workflow first.

## Inputs
- Read-only credentials for the monitor (Sentry/Datadog/OTel backend).
- Release identifier and time window (default: last 1h on a fresh deploy; 24h otherwise).
- Routes or features in scope.
- Masking rules on the provider.

## Workflow
1. Query exception groups within the window and scope. For each group record: title, release, routes, affected users, events, first_seen, last_seen.
2. Rank by (users affected × frequency). Ignore groups below a noise floor the provider defines; state the floor.
3. For each ranked group, check: is there a source map resolving the stack? If not, say so — unresolved stacks are near-useless.
4. Mask any PII the provider surfaces. Do not export raw user records. Keep aggregate counts and redacted exemplars.
5. State source coverage: what % of frontend sessions, what % of backend requests, feed into this view. A group that looks small may be large in a 10%-sampled source.
6. Hand confirmed groups to `ui-root-cause` with reproduction hints (route, user agent, release).

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Production health summary.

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
