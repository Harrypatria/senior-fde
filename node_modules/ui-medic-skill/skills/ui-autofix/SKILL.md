---
name: ui-autofix
description: Generate or apply scoped code repairs for UI defects, with explicit permission and bounded blast radius.
---

# ui-autofix

## Purpose
The only UI Medic subskill that mutates user source code. Produces a targeted patch for a verified finding, runs the matching tests, and stops. Follows the root `SKILL.md` contract and the safety gate.

## When to invoke
Invoke when **all** of these hold:
- A finding exists with a confirmed root cause or a top-ranked hypothesis plus a discriminating test (`evidence_type` is `observed`, `synthetic` or `telemetry_backed`).
- The user has granted write access and named a target branch.
- The fix fits within one or two files or a bounded refactor the user has acknowledged.

Do **not** invoke when:
- Only a symptom is known (route to `ui-root-cause` first).
- The finding is in a third-party dependency (recommend an upgrade or pin, do not patch node_modules).
- The requested action is a merge, a deploy, or a change to production configuration.
- The repair would require broad architectural change — stop and surface the trade-off instead.

## Inputs
- Finding JSON conforming to `schemas/finding.schema.json` with `root_cause` or top hypothesis.
- Repository path, target branch, and permission to write.
- Test command(s) that exercise the affected journey.
- Acceptance criteria for the fix (what must be true after the patch).
- Design tokens / accessibility baseline, when the fix touches UI surface.

## Workflow
1. **Confirm permission and scope.** Refuse if any item in *When to invoke* fails.
2. **Reproduce the failure** on the current `HEAD` of the target branch. If it does not reproduce, stop and reclassify the finding as `INCONCLUSIVE`.
3. **Identify the narrowest responsible layer.** Prefer the layer that owns the invariant (state reducer, validator, accessibility attribute, token) over a UI-local workaround.
4. **Draft the patch** as a unified diff. Preserve unrelated behaviour and user changes; do not reformat untouched code.
5. **Add or extend a regression test** that would have caught the finding. The test must fail on `HEAD` without the patch.
6. **Run the matched tests** — unit, journey, or relevant linter. Never weaken assertions, remove `aria-*` attributes, suppress errors, or widen a type to make a check pass.
7. **Record the result** in a finding update: `verification.status`, tests run, before/after evidence.
8. **Stop.** Do not merge, deploy, open a PR, or reformat the repository.

## Output contract
**Primary output:** Unified diff, list of tests run, and the updated finding JSON.

Required fields:
- `diff` — patch text, rooted at repo top.
- `files_touched` — list of paths.
- `tests_run` — command and result (`PASS`, `FAIL`, `BLOCKED`, `NOT_RUN`).
- `regression_test_added` — path and name.
- `verification` — `status`, tests, result, evidence references.
- `rollback_plan` — exact command or revert SHA strategy.

## Decision rules
- `OBSERVE` and `RECOMMEND` are the defaults. `REPAIR` only after explicit authorisation.
- A green test is proof of a passing assertion, not a proof of the fix; the added regression test must target the specific failure mode.
- Prefer removing a bug to adding a workaround. Prefer fixing an invariant to catching it downstream.
- If the fix touches accessibility, performance budgets, or security, flag it for a second check from `ui-accessibility-audit`, `ui-performance-audit`, or a security review before marking `fixed`.

## Failure modes and mitigations
- **Patch does not resolve the finding:** revert, reopen the finding with the new evidence, and route to `ui-root-cause`.
- **Patch resolves the symptom but breaks another test:** revert; either widen scope with user approval or decline the fix.
- **Branch is dirty or ahead of the user's working copy:** stop and ask before rebasing or stashing their work.
- **No test infrastructure for the affected journey:** add the minimum test harness required, then the regression test. Declare the added infra in the output.
- **Tool unavailable (no test runner, no linter):** mark the relevant checks `BLOCKED`; do not simulate a result.

## Acceptance criteria
- Diff is minimal and scoped to the finding.
- A regression test that fails before and passes after the patch exists.
- All previously-passing tests still pass.
- No accessibility semantics, security guard, or type narrowness was removed to make the check pass.
- Finding is updated with verified evidence.
- No merge, deploy, or branch push unless explicitly requested in the same turn.

## Related skills
`ui-root-cause` (upstream — supplies the cause), `ui-regression-test` (downstream — extends suite), `ui-severity-engine` (confirms severity before fix is marked `fixed`), `ui-context-discovery` (consulted when the fix touches project conventions).
