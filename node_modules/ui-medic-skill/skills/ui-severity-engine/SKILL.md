---
name: ui-severity-engine
description: Prioritise defects consistently.
---

# ui-severity-engine

## Purpose
Prioritise defects consistently. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke on every finding, before it reaches the quality report. This is the only skill authorised to set `severity` in `schemas/finding.schema.json`.

Do **not** invoke when:
- The finding is still a `candidate` without confirmation — severity is premature.
- The scoring would be guessed without the required inputs (criticality, scope, frequency). Fetch inputs first.

## Inputs
- Finding JSON with symptom and reproduction.
- Critical-journey list for the product (which routes/actions are revenue, safety, or trust-critical).
- Scope estimate: % of users or sessions affected (from `ui-session-intelligence` or declared).
- Frequency estimate: occurrences per affected session.
- Workaround presence: can a user complete the task another way.
- Data/security risk flag.

## Workflow
1. Score each input on a bounded scale: criticality (0–3), user_impact (0–3), scope (0–3), frequency (0–3), data_or_security_risk (0–3), workaround (-1 if easy, 0 none).
2. Map to severity:
   - **P0** — critical journey broken for a material cohort, OR data/security risk, OR no workaround.
   - **P1** — critical journey degraded; or non-critical journey broken for a large cohort.
   - **P2** — non-critical path affected; workaround exists; narrow scope.
   - **P3** — cosmetic or edge-case; no measurable task impact.
3. Record `confidence` separately (0–1). Low-confidence inputs (unverified scope, guessed frequency) must not bump severity up; mark the uncertainty and keep severity at the floor the evidence supports.
4. Never raise severity for taste. "Ugly button" is not P1 unless it breaks the journey.
5. Never lower severity to ease a schedule. Severity reflects impact, not willingness to fix.
6. Attach the rationale: one sentence per input score, so a reviewer can disagree with the inputs, not the output.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Severity and impact rationale.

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
