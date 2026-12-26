---
name: ui-visual-audit
description: Inspect visual hierarchy, layout, typography and visual consistency.
---

# ui-visual-audit

## Purpose
Inspect visual hierarchy, layout, typography and visual consistency. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- The task describes a visual defect ("looks broken", "off", "wrong", "misaligned") and a route or screenshot is available.
- A build or deploy just landed and a visual regression sweep is needed before release.
- A design reference (Figma frame, mock, brand guideline) exists and the shipped UI needs to be checked against it.

Do **not** invoke when:
- The symptom is functional (click does nothing, form errors) — route to `ui-functional-audit`.
- Only text/perf/a11y is in scope.
- No rendered output is accessible (pre-build repo only) — route to `ui-design-governance` instead.

## Inputs
- Target route(s) at specified viewport(s). If references exist, matching frames.
- Baseline screenshots if a regression check is requested; otherwise none required.
- Design tokens or style guide where available (consistency checks).

## Workflow
1. Capture screenshots at each requested viewport in a known, stable state (no animations mid-flight, no transient toasts).
2. Compare against reference where one exists; otherwise compare across viewports, states, and routes for internal consistency.
3. Check each of: alignment, spacing rhythm, density, type scale, contrast, visual hierarchy, component variant consistency, overlay/modal stacking, clipping and overflow.
4. Record every finding with: route, viewport, state, user_impact (what the user sees wrong and why it matters), evidence (screenshot path or coordinates). Subjective taste notes without user impact are discarded.
5. If a reference comparison is diff-based, store both images and the diff image; do not describe a visual delta in prose only.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Visual audit with route/viewport evidence.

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
