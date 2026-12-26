---
name: ui-accessibility-audit
description: Evaluate accessibility with automated and manual checks.
---

# ui-accessibility-audit

## Purpose
Evaluate accessibility with automated and manual checks. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- WCAG conformance is an explicit acceptance criterion (procurement, public-sector, regulated industries).
- Keyboard-only or screen-reader use is listed in critical journeys.
- A new interactive component is introduced (custom select, modal, tabs, carousel).

Do **not** invoke when:
- The target is a pure backend, API, or non-UI surface.
- The user asks for a general "fix the UI" sweep with no a11y scope — note that a11y was not in scope rather than skip silently.

State the target: WCAG 2.1 AA by default; raise to 2.2 AA or AAA only when the user asks.

## Inputs
- Route and the critical journey through it.
- Target standard (default: WCAG 2.1 AA).
- Access to a headless browser with axe-core/pa11y for the automated layer.

## Workflow
1. Run the automated layer first (axe-core or equivalent). Record raw rule hits; do not treat zero as "accessible".
2. Manual keyboard sweep of the critical journey: Tab order, visible focus at every stop, no keyboard trap, Esc behaviour on dialogs, Enter/Space on buttons, arrow keys on composite widgets.
3. Semantic check: headings form an outline, landmarks present once, form controls have programmatic labels, errors are associated and announced.
4. Visual check: contrast at every text/control, focus indicator contrast, 200% zoom, 400% reflow, reduced-motion respected.
5. Screen-reader spot-check on one critical journey (NVDA/VoiceOver) if available. Record the announcement, not the intention.
6. For each finding: WCAG SC reference, severity, remediation, and whether it blocks the critical journey (blocks → P0/P1).

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** WCAG-mapped findings and coverage.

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
