---
name: ui-dead-click-detection
description: Detect clicks that appear to have no meaningful outcome.
---

# ui-dead-click-detection

## Purpose
Detect clicks that appear to have no meaningful outcome. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- Telemetry emits `ui.dead_click_candidate` events (per `schemas/telemetry-event.schema.json`) on a component.
- A synthetic run clicked a control and the expected outcome did not occur within the acknowledgement budget.
- Users report "button does nothing" and a reproduction exists.

Do **not** invoke when:
- The element is intentionally non-interactive (a label, a decorative icon) — note as `expected_noop` and move on.
- The element is disabled with a programmatic reason exposed — not a dead click, surface the disable reason.

## Inputs
- Target element: selector, role, accessible name.
- Expected outcome: navigate, state change, feedback, async request completion.
- Acknowledgement budgets: 300 ms for visible feedback, 2 s for request completion (override if the product defines its own).

## Workflow
1. Classify the control: interactive (button, link, menuitem, custom with click handler) vs non-interactive. Non-interactive clicks are `expected_noop`.
2. Fire a click (synthetic) or inspect the telemetry event. Record within budget: DOM mutation, URL change, network request fired, focus change, visible feedback (toast, spinner, modal).
3. If none of the above occurred within the budget: mark `candidate`.
4. Disambiguate: analytics-only handler (fires beacon, no UX effect — allowed), handler threw (console error), handler attached but no state change (business logic bug), handler not attached (framework hydration gap, event delegation miss).
5. Keep the `candidate` label until a confirming test runs. A single dead click event in a 24h window does not confirm a defect; require repeat or synthetic reproduction.
6. Emit a finding with: selector, accessible name, expected outcome, observed outcome, acknowledgement budget used, repro URL.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Dead-click candidates with corroboration.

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
