---
name: ui-root-cause
description: Trace symptoms to likely technical causes.
---

# ui-root-cause

## Purpose
Trace symptoms to likely technical causes. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Gatekeeper before `ui-autofix`. Invoke when:
- A finding has a symptom and reproduction but `root_cause` is still null or only a ranked hypothesis set exists.
- A fix has been attempted and the symptom returned — rebuild the causal chain with the new evidence.
- Two findings share a symptom and need to be merged or kept separate.

Do **not** invoke when:
- `root_cause` is already confirmed by a discriminating test (go straight to `ui-autofix`).
- The evidence is third-party (ad network, CDN, upstream API) and no instrumentation on our side can move the question.

## Inputs
- Finding JSON with reproduction steps.
- Access to the responsible layer stack: source tree, console/network trace, server logs, telemetry.
- The latest commits touching the affected component or route.
- Acceptance criteria for "root cause confirmed" (which assertion would settle it).

## Workflow
1. Reconstruct the chain top-down: observed symptom → user interaction → DOM/state → component → request → API → persistence → source change. Attach evidence at each node where it exists; mark the node `missing` otherwise.
2. List the earliest node where evidence runs out. The remaining distance is the hypothesis space.
3. Enumerate ranked hypotheses for that gap. Each hypothesis carries a confidence (0–1) and a **discriminating test**: one check that would falsify it in a single run.
4. Run the cheapest discriminating test if tooling allows; if not, hand back the test as the next action and stop.
5. On confirmation, set `root_cause` to the smallest statement that explains the symptom (one commit, one function, one config value, one API contract break). Avoid "complex interaction of X and Y" when a single owner exists.
6. If two findings resolve to the same cause, merge; if they share a symptom but not a cause, keep separate and cross-link in `evidence`.
7. Never infer root cause from severity, popularity of the component, or prior incidents — only from evidence.

## Output contract
**Primary output:** Causal chain and ranked hypotheses.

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
