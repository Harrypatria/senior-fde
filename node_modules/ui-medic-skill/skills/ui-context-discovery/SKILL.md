---
name: ui-context-discovery
description: Discover product, repository, URL and environment context.
---

# ui-context-discovery

## Purpose
Discover product, repository, URL and environment context. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
First skill invoked for every task that writes, tests, or audits a specific application. Always runs before `ui-autofix`, `ui-journey-tester`, `ui-regression-test`, `ui-behaviour-instrumentation`, or any writer skill.

Invoke when:
- The orchestrator has classified the task (`GREENFIELD`, `BROWNFIELD_URL`, `BROWNFIELD_REPO`, `PRODUCTION`, `CONTINUOUS`, `MIXED`) and has an artefact to inspect.
- Project context is needed to pick between candidate fixes, tests, or events.

Do **not** invoke when:
- The task is purely an abstract design question with no target repo or URL.
- Context from a previous turn in the same task is still fresh and the scope has not changed.

## Inputs
- Classification mode and target (URL, repo root, deployment id, or description).
- Access level granted.
- Any user-supplied answers to earlier framing questions.
- Hints from `templates/project-context.md` if the user has filled it.

## Workflow
1. Record what evidence is actually available. Never infer source details from a rendered page; never infer production behaviour from source.
2. For `BROWNFIELD_REPO`, read in order: `package.json` or equivalent manifest → framework config → routing entry → test runner config → design tokens → env templates. Stop at the first file that answers each category.
3. For `BROWNFIELD_URL`, capture: canonical URL, declared framework from markup, visible routes (`<a href>`), language, viewport, noscript behaviour, cookie banner state. No active scans.
4. For `GREENFIELD`, record only what the user stated; separate `assumed` from `confirmed`.
5. Emit a structured context object: mode, framework, routes, tests command, design tokens path, telemetry presence, security posture (CSP, cookie flags), unknowns.
6. List up to three single-answer questions, each unblocking a concrete next skill. Never ask more than three in one turn.
7. Hand off to the next skill in the routing table with the context object attached; do not duplicate the discovery in the downstream skill.

## Output contract
**Primary output:** Context map and access plan.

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
