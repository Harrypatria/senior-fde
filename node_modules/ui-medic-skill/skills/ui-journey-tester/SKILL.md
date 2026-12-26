---
name: ui-journey-tester
description: Exercise end-to-end user journeys.
---

# ui-journey-tester

## Purpose
Exercise end-to-end user journeys. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- A named user journey (signup, checkout, settings change, auth flow) must be exercised end-to-end.
- A build, staging environment, or local preview is reachable with a synthetic account.
- Acceptance criteria exist or can be derived from the frame.

Do **not** invoke when:
- Only a single component or visual question is at stake (route to `ui-visual-audit` or `ui-functional-audit`).
- The journey would require real customer data, real payment, or a destructive action against a shared environment.
- The target is production without a safe synthetic lane.

## Inputs
- Journey name, entry URL, and success criteria (what state proves the journey completed).
- Synthetic credentials, test payment card, or feature-flag overrides.
- Viewports to cover (default: 360×800, 768×1024, 1280×800).
- Allowed and forbidden actions (data created, cleanup command).
- Timeout and retry budget.

## Workflow
1. Confirm scope, write access to the target environment, and the forbidden-actions list. Refuse if any item would touch real customer data.
2. Translate the journey into ordered steps: `given` → `when` → `then`. Each step names the selector strategy and the observable success signal.
3. For each viewport in scope:
   a. Start from the entry URL in a clean browser context.
   b. Run steps with explicit waits on observable state, not on timeouts.
   c. Capture screenshot and DOM snapshot at each `then`.
   d. Record network and console streams for correlation.
4. On a failing step, retry once with a longer wait budget; if still failing, stop the journey and mark it `FAIL` — do not skip ahead.
5. Run the declared cleanup action (delete test row, log out, reset flag) before exiting.
6. Produce one finding per failed step, separate from one summary of the whole journey.

## Output contract
**Primary output:** Journey results and evidence.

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
