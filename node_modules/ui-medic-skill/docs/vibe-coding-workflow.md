# Vibe-coding workflow (stage 07)

The end-to-end pipeline for taking a rough prompt to a release-gated web application through UI Medic. Seven phases. Each phase names an entry condition, the subskills invoked, the evidence artefact produced, and the exit gate.

Severity routing: every finding, in every phase, goes through `ui-severity-engine`. Code mutation: every write, in every phase, goes through `ui-autofix` with explicit permission. Telemetry: every event, in every phase, respects the `ui-behaviour-instrumentation` consent/sampling preconditions.

| # | Phase | Entry | Subskills | Evidence artefact | Exit gate |
|---|---|---|---|---|---|
| 1 | Brief | User supplies a rough prompt. | — | `templates/vibe-coding-brief.md` filled in. | Goals, users, non-goals, critical journeys, constraints are all named. If any is empty, do not continue. |
| 2 | Frame | Brief complete. | `ui-context-discovery`, `ui-design-governance` | A context note and an initial token set. | At least three critical journeys are listed, with an acceptance criterion each. |
| 3 | Scaffold | Context note complete. | `ui-autofix` (recommend-only), `ui-design-governance` | A runnable skeleton with routes stubbed. | The dev server starts. No business logic yet. |
| 4 | Build under gate | Scaffold runnable. | `ui-autofix` (write permission for named branch), `ui-state-validator`, `ui-functional-audit`, `ui-visual-audit`, `ui-accessibility-audit`, `ui-responsive-audit` | Working increments on a feature branch. Findings emitted to `schemas/finding.schema.json`. | For each increment: `ui-journey-tester` + `ui-regression-test` both PASS. Anything else is `NOT_RUN`, `BLOCKED`, or `INCONCLUSIVE`. |
| 5 | Instrument | At least one journey passes. | `ui-behaviour-instrumentation` | A minimal event map against `schemas/telemetry-event.schema.json`. | Consent state, masking, and sampling rate are declared. PII drop list enforced in code. |
| 6 | Observe | Instrumentation live in a staging-like environment. | `ui-production-monitor`, `ui-session-analyser`, `ui-dead-click-detection`, `ui-friction-detection`, `ui-telemetry-correlation`, `ui-production-impact` | A read-only summary. Rate claims require denominator + observation window + confidence. | No P0/P1 open for a critical journey. Correlation ≠ causation enforced in every finding. |
| 7 | Release | Observe exit gate met. | `ui-quality-benchmark`, `ui-regression-test` | A quality report against `schemas/quality-report.schema.json`. | Release readiness is `READY` or `READY_WITH_RISKS`. A confirmed P0 blocks. |

## Non-goals of this workflow

- It does not auto-ship. No merge, no deploy, no publish happens without an explicit human approval at phase 7.
- It does not infer what is not in the brief. If goals or journeys are missing, the agent asks; it does not invent.
- It does not call anything "working" until phase 4's exit gate is met. Lab tests are not field data; synthetic runs are not users.
- It does not run `ui-autofix` in write mode until phase 4, and never without a target branch and acceptance test.

## How to use it from an agent harness

Read `AGENTS.md` first, then invoke the orchestrator (`SKILL.md`) with the filled brief as input. The orchestrator picks the subset of subskills named in the table above; do not fan out to every skill under `skills/`.
