---
name: ui-functional-audit
description: Test controls, navigation, forms and user-visible functionality.
---

# ui-functional-audit

## Purpose
Test controls, navigation, forms and user-visible functionality. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- A user-reported symptom points at interaction: click/tap does nothing, button appears disabled when it should not be, form rejects valid input, navigation lands on the wrong route.
- A new feature ships and its control surface needs a sweep before release.
- Dead-click or repeated-click telemetry has flagged a component — pair with `ui-dead-click-detection`.

Do **not** invoke when:
- The symptom is purely visual, performance, or accessibility.
- The action would submit payments, send messages, delete data, or trigger any irreversible side effect without the explicit `allow_irreversible` scope flag.

## Inputs
- Route and selector(s) for the control surface under test.
- Expected outcome stated in observable terms ("after submit, URL should contain `/success` and server should return 200").
- Credentials for a non-privileged synthetic account if auth is required.
- List of irreversible actions to skip (defaults: payment, purchase, send message, delete, publish).

## Workflow
1. Enumerate the actionable elements on the target route: links, buttons, form controls, menu items.
2. For each, note disabled state and preconditions. Skip anything flagged irreversible.
3. Execute in order: hover → focus → activate (Enter/Space/click). Record for each: observable outcome, network calls made, URL change, DOM state change, console errors.
4. Compare observed vs expected. If no expectation was supplied, mark `INCONCLUSIVE` and record what was observed — do not invent an expectation after the fact.
5. For forms: test valid, invalid, boundary, and empty submissions. Submit only against staging or synthetic data.
6. Produce findings with reproduction steps that another agent or human can replay unchanged.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Functional test matrix.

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
