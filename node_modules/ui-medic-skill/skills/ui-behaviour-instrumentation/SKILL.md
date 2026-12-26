---
name: ui-behaviour-instrumentation
description: Design optional privacy-first first-party telemetry.
---

# ui-behaviour-instrumentation

## Purpose
Design optional privacy-first first-party telemetry. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- The user asks to add or review first-party UI telemetry (dead-click signals, friction events, state transitions, task outcomes).
- An existing analytics setup needs a privacy and schema review against `schemas/telemetry-event.schema.json`.
- A `BROWNFIELD_REPO` lacks the event coverage that `ui-behaviour-analyser` or `ui-friction-detection` would consume.

Do **not** invoke when:
- Consent framework, privacy counsel sign-off, or a data-processing agreement is missing — surface the blocker instead.
- The user wants full session replay by default (out of scope; recommend a vendor path with user consent).
- The request is to analyse existing data (route to `ui-behaviour-analyser`).

## Inputs
- Repository root and the entry/root component where the SDK will mount.
- Consent state source (banner, CMP, server flag) and the default when unknown.
- Pseudonymous ID strategy (cookie, localStorage, first-party server).
- Allowed destinations (PostHog project, Sentry DSN, OpenTelemetry collector).
- Masking policy (CSS selectors to redact, field types to never capture).
- Sampling and retention budget.

## Workflow
1. Read the current consent and PII stance. Stop if either is undefined and request the single missing piece.
2. Draft the minimum event set required by the consuming skills (`ui.click`, `ui.dead_click_candidate`, `ui.repeated_click_candidate`, `ui.form_submit`, `ui.form_error`, `ui.navigation`, `ui.js_error`, `ui.state_change`, `ui.web_vital`, `ui.task_outcome`). Omit anything no skill consumes.
3. Map each event to its `source`, `properties`, and masking rule. Every mapped event must validate against `schemas/telemetry-event.schema.json`.
4. Define the correlation strategy: `session_id`, `interaction_id` and `correlation_id` must survive through to server logs for `ui-telemetry-correlation`.
5. Specify failure modes: SDK init failure must not break the page; a dropped event must not block the user.
6. Produce the SDK scaffold or the integration patch (PostHog/Sentry adapter). Hand write access off to `ui-autofix`; do **not** commit code from this skill.
7. Produce the privacy summary: what is captured, what is masked, consent dependency, retention, deletion endpoint.

## Output contract
**Primary output:** Instrumentation plan and event contract.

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
