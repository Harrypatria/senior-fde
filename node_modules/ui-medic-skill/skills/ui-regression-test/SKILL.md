---
name: ui-regression-test
description: Verify fixes and protect adjacent behaviour.
---

# ui-regression-test

## Purpose
Verify fixes and protect adjacent behaviour. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- `ui-autofix` has shipped a patch and the regression contract must be asserted.
- A previously-fixed finding is reopening, to decide whether the regression test was missing or weakened.
- A release gate needs the current regression suite re-run against staging.

Do **not** invoke when:
- No reproducible case exists (route back to `ui-root-cause`).
- The intent is to *add* new coverage unrelated to a finding (route to `ui-quality-benchmark` for coverage work).

## Inputs
- Finding ID and its reproduction steps.
- Pre-patch and post-patch commits (SHAs).
- Test runner command(s) and the path of the suite to extend.
- Adjacent states worth guarding (null input, retry, denied, empty list, slow network).
- Baseline screenshots or snapshots if the finding was visual.

## Workflow
1. Reproduce the original failure on the **pre-patch** SHA. If it does not reproduce, mark `INCONCLUSIVE` and stop; the regression test would be guarding nothing.
2. Add a focused test that fails on the pre-patch SHA with a message that names the finding ID.
3. Add 1–3 adjacent-state tests only if the fix's surface touches them. Do not fan out speculatively.
4. Switch to the post-patch SHA. Run the new tests plus the nearest existing suite (same file or same journey).
5. Record results per test: `PASS`, `FAIL`, `BLOCKED`, `INCONCLUSIVE`. Compare before/after under the same browser, viewport and seed.
6. If any newly-added test is flaky across 3 runs, mark it `INCONCLUSIVE` and add an explicit wait or seed, rather than a retry loop.
7. Emit a quality report delta: coverage gained, time added, flake rate.

## Output contract
**Primary output:** Regression suite and verification status.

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
