---
name: ui-responsive-audit
description: Validate responsive behaviour across viewport and input modes.
---

# ui-responsive-audit

## Purpose
Validate responsive behaviour across viewport and input modes. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- The product supports multiple form factors and a layout change has landed.
- A user reports a defect that reproduces only on a specific viewport or orientation.
- New breakpoints or a container-query refactor shipped.

Do **not** invoke when:
- The product is explicitly desktop-only or kiosk-only and the viewport is fixed.
- The responsive defect is already localised to a single component — route to `ui-visual-audit` on that component.

## Inputs
- Supported breakpoints (ask if unstated; default: 360, 768, 1024, 1440).
- List of routes to sweep.
- Orientation matrix (portrait, landscape) where mobile is in scope.
- Any explicit unsupported device set (e.g., "no IE, no browsers below 2% share").

## Workflow
1. For each (route × viewport × orientation) cell, capture a screenshot in a known idle state.
2. Check per cell: horizontal overflow, text wrapping and truncation, sticky header/footer behaviour, nav collapse, touch target size (≥ 44×44 CSS px on touch viewports), table reflow, dialog sizing, safe-area insets on notched devices.
3. Classify each defect: **responsive bug** (our layout fails on supported viewport) vs **unsupported device** (viewport outside stated support — note, do not file).
4. Cross-reference `ui-design-governance` tokens: a breakpoint-specific defect that is actually a token/density choice goes to that skill instead.
5. Record findings with viewport, orientation, DPR, and whether the cell was in the stated support matrix.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Responsive matrix and defects.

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
