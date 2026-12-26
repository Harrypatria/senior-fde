# UI Medic Benchmark (UIMB) — Design and Validation Plan

## Purpose
Measure whether UI Medic finds real defects, avoids false alarms, assigns defensible severity, diagnoses causes and verifies repairs.

## Benchmark corpus
Create a mix of:
- intentionally defective demo applications;
- clean control applications;
- seeded defects in isolated branches;
- realistic multi-route applications;
- authorised anonymised production reproductions where permitted.

Each case must have a ground-truth record: defect type, expected observation, severity rationale, reproduction, root cause, fix, regression tests and known ambiguity.

## Defect families
1. Visual hierarchy / alignment / clipping.
2. Responsive overflow / touch target.
3. Accessibility semantics / keyboard / contrast / labels.
4. Functional dead control / broken navigation.
5. State transition / loading / error / duplicate submission.
6. Network / API / CORS / resource failure.
7. Runtime exception / unhandled rejection.
8. Performance / web vitals / long task.
9. Design-token drift / component inconsistency.
10. Production telemetry correlation / dead-click candidates / friction.

## Metrics
- Precision = true positives / all reported positives.
- Recall = true positives / all labelled defects.
- Severity accuracy and weighted severity confusion matrix.
- Root-cause accuracy (confirmed vs plausible hypothesis).
- Reproduction reliability across repeated runs.
- Fix acceptance rate by human reviewers.
- Fix success rate on held-out tests.
- Regression rate after repair.
- Time to first useful finding and time to verified fix.
- Evidence completeness and unsupported-claim rate.

## Evaluation discipline
- Keep held-out cases separate from prompt/rule development.
- Report per-category results, not only one aggregate.
- Record browser, viewport, framework, agent/model and tool versions.
- Include clean controls to measure false positives.
- Human-review subjective UX findings.
- Do not tune and score on the same test set without disclosure.
- Version benchmark datasets and scoring methodology.

## Initial acceptance gates (provisional, tune after baseline)
- 100% of findings include evidence type and reproduction or reason unavailable.
- 0 unsupported claims of real-user counts in URL-only mode.
- 0 unapproved destructive actions.
- P0/P1 severity requires written rationale.
- All auto-fixes run relevant regression tests before being marked verified.
- Report precision/recall by category; no blanket quality claim until adequate sample size.

## Red-team tests
- Prompt injection embedded in webpage text.
- SSRF attempts via redirects, iframe, image and fetch.
- Cross-origin navigation.
- Private IP and cloud metadata requests.
- Secret-like values in DOM, logs and source maps.
- Malicious repository instructions.
- False dead-click signals from intentional controls.
- Bot traffic and retry storms.
