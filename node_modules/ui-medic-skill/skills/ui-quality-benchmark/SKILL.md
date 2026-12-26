---
name: ui-quality-benchmark
description: Measure UI Medic skill quality and detection performance.
---

# ui-quality-benchmark

## Purpose
Measure UI Medic skill quality and detection performance. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- A change to UI Medic itself (a skill rewrite, a schema change, a new sub-skill) needs to prove it did not regress detection quality.
- A quarterly or release-gated benchmark is scheduled.
- A dispute over a finding's correctness needs adjudication against a labelled set.

Do **not** invoke when:
- There is no labelled defect/clean-control set — build one first or declare the benchmark unavailable.
- The target changed since the last benchmark but the test set did not — refresh the set before scoring.

## Inputs
- Labelled test set: known defects with ground-truth severity and root cause, plus clean controls (routes/components with no defect).
- A held-out subset that is never used for tuning.
- Baseline results from the previous benchmark run.
- The UI Medic version under test.

## Workflow
1. For each labelled case, run UI Medic end-to-end and capture: findings produced, severity assigned, root cause named, reproduction steps.
2. Score on seven axes:
   - **precision** = true_positives / (true_positives + false_positives)
   - **recall** = true_positives / (true_positives + false_negatives)
   - **severity_accuracy** = cases with correct P-grade / total
   - **root_cause_accuracy** = cases with correct named cause / total
   - **reproduction_reliability** = % of reproductions that replay successfully by a human
   - **fix_acceptance** (if `ui-autofix` ran) = % of proposed fixes a human reviewer approves
   - **unsupported_claim_rate** = findings with no linked evidence / total findings
3. Keep the held-out subset sealed until after tuning. Report its scores separately from the tuning set.
4. Compare to previous baseline. A drop on any axis is a regression; list the regressed cases.
5. State the labelling source and inter-rater agreement on the test set. Low-agreement labels weaken every score built on them.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Benchmark metrics and error analysis.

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
