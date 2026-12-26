---
name: ui-behaviour-analyser
description: Determine whether interaction patterns indicate friction or defects.
---

# ui-behaviour-analyser

## Purpose
Determine whether interaction patterns indicate friction or defects. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- A `ui-dead-click-detection` or `ui-friction-detection` candidate needs its behavioural chain explained (repeat clicks on `save` followed by no state change).
- Telemetry shows an interaction pattern (rage clicks, repeated submits, back-and-forth navigation) and the question is "what actually happened".
- Multiple findings share an interaction pattern and the root behaviour needs to be named before fixing.

Do **not** invoke when:
- There is no telemetry or synthetic reproduction — invoke `ui-behaviour-instrumentation` first.
- The symptom is visual only; no interaction is involved.

## Inputs
- Telemetry events conforming to `schemas/telemetry-event.schema.json`, or a synthetic run trace.
- Interaction identifier, session identifier, route.
- Known expected behaviour for the interaction (what *should* happen on click).

## Workflow
1. Pull the event sequence for the interaction window: click → state change → network → feedback → outcome. Preserve order and timestamps.
2. For each repeated action, test whether the first action had an observable effect (DOM mutation, network call, URL change, visible feedback). If yes, the repeats are user habit, not defect — mark `expected`.
3. If the first action had no observable effect within the handler's declared budget (default 300 ms for click acknowledgement, 2 s for request completion feedback), classify as `candidate` and attach the measured latency.
4. Separate the units: one user may have many sessions; one session has many events; one synthetic run must never be aggregated with real users.
5. Report sample counts and the denominator (sessions in window, not events). Repeated clicks alone are never proof — require state/feedback/outcome evidence.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Behavioural diagnosis.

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
