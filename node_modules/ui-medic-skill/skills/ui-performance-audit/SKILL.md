---
name: ui-performance-audit
description: Assess lab and field performance evidence.
---

# ui-performance-audit

## Purpose
Assess lab and field performance evidence. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- A measured regression: Core Web Vitals in field data crossed a budget; a route feels "slow" with evidence.
- Pre-release gate on a performance-sensitive route (landing, checkout, dashboard first paint).
- A heavy change landed: new vendor script, image asset, font, framework upgrade.

Do **not** invoke when:
- Only one user reported slowness and no telemetry supports it — ask for a reproduction or a field metric first.
- The target is not user-facing rendered HTML (API, batch job).

## Inputs
- Route(s) under test.
- Budgets if any (LCP ≤ 2.5s, INP ≤ 200ms, CLS ≤ 0.1 by default when unspecified).
- Lab network/CPU profile (defaults: simulated 4G, 4x CPU slowdown for mid-range mobile).
- Field data source if available (CrUX, RUM provider).

## Workflow
1. State the data type up front: **lab** (Lighthouse/WebPageTest synthetic run) vs **field** (CrUX/RUM aggregated real users). Never mix them in one metric statement.
2. Run 3 synthetic passes minimum; report the median, not the best run.
3. Core Web Vitals: LCP, INP, CLS. Supporting: TTFB, FCP, TBT, resource breakdown.
4. For each metric that breaches budget: name the responsible layer (server response, render-blocking resource, long task, layout shift source, slow interaction handler). Attach evidence (trace span, waterfall, element, stack).
5. For field data: state sample size, device/connection mix, and whether the route meets CrUX eligibility. If not eligible, say so instead of omitting.
6. Do not present CrUX as click or session analytics — it is aggregated performance only.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Performance report and optimisation plan.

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
