---
name: ui-network-inspector
description: Inspect network requests and dependency failures.
---

# ui-network-inspector

## Purpose
Inspect network requests and dependency failures. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- A request fails and the UI shows no feedback or wrong feedback (silent 500, 401 that looks like success, aborted request).
- CORS, CSP, mixed-content or third-party loader is suspected.
- A performance finding points at the network layer (slow waterfall, blocking resource).

Do **not** invoke when:
- The problem is entirely client-side (state, render) — the network is clean.
- No HAR, no browser trace, no backend log is accessible; nothing to inspect.

## Inputs
- Route and the interaction that triggers the requests.
- Access to DevTools, HAR capture, or server access logs.
- Allowed headers/payloads to surface (default: mask authorization, cookies, request/response bodies with PII).

## Workflow
1. Capture the request(s) for the interaction. Record for each: method, URL, status, timing phases (DNS, connect, TTFB, download), size, resource type, initiator.
2. Mask by default: `Authorization`, `Cookie`, `Set-Cookie`, tokens in URL or payload, any field matching PII patterns. Note what was masked.
3. Classify failure mode: network error (DNS, connect, TLS), CORS pre-flight failure, CSP block, 4xx (client), 5xx (server), timeout, third-party loader failure.
4. Do not claim backend cause from a 5xx alone; it could be a gateway, upstream, or our server. Attach the trace_id if present and hand to `ui-telemetry-correlation`.
5. For CORS: state the exact mismatched header (origin, method, headers list, credentials). Remediation sits on the server, not the client.
6. Output a timeline the next skill can join on by `correlation_id` or `request_id`.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Sanitised network diagnostics.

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
