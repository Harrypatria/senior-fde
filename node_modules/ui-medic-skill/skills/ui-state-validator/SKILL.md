---
name: ui-state-validator
description: Model and test component and application state transitions.
---

# ui-state-validator

## Purpose
Model and test component and application state transitions. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- A component or flow has non-trivial state (loading, empty, error, retry, optimistic, offline) and one or more states look stuck, impossible, or missing.
- A new async operation ships (form submit, data fetch, upload) and its state machine needs a sweep.
- Users report "I don't know what happened" — an ambiguous state is the likely cause.

Do **not** invoke when:
- The component is stateless (pure display) — nothing to validate.
- The state is server-owned and no client state exists.

## Inputs
- Target component or flow.
- The expected state set and transitions, written down. If unwritten, derive it first and confirm before testing.
- Trigger list: user actions, server responses, timers, network events.

## Workflow
1. Enumerate states: `idle`, `loading`, `empty`, `success`, `partial`, `validation_error`, `server_error`, `retry`, `offline`, `disabled`, `permission_denied`, `concurrent_edit`. Mark which apply to this flow.
2. Enumerate transitions: for each state, which triggers can leave it, and to which target state.
3. Test each transition. Record: trigger, expected target, observed target, visible feedback during transition.
4. Flag: **stuck** (state never leaves despite trigger), **impossible** (transition fires but target is invalid), **missing** (a trigger has no defined handler), **ambiguous** (same visible output across different states).
5. Concurrency: fire two triggers in quick succession; confirm the resolver (latest-wins, first-wins, serialise). An undefined resolver is a finding.
6. Offline/retry: force network loss mid-transition. Confirm the flow either recovers or lands in a named `offline` state with user-visible explanation.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** State machine and transition defects.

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
