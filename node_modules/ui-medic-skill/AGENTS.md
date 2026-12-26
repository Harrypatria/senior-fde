# UI Medic — Agent Harness Instructions

When using UI Medic from any agent harness (Claude Code, Codex, Gemini, Cursor, OpenCode, Copilot, Antigravity, Hermes, Kimi, Muse):

1. **Invoke the orchestrator first.** Read `SKILL.md` before loading any subskill. Do not fan out to every skill in `skills/`; the orchestrator picks the subset that the task actually needs.
2. **Severity goes through `ui-severity-engine`.** Do not inflate P0/P1 for aesthetic preferences. Confidence is recorded separately from severity.
3. **`ui-autofix` is `RECOMMEND` by default.** Never write to a branch without written permission, a target branch name, and an acceptance test. Never merge or deploy.
4. **Telemetry only after preconditions.** `ui-behaviour-instrumentation` and all consumers (`ui-session-analyser`, `ui-friction-detection`, `ui-dead-click-detection`, `ui-telemetry-correlation`, `ui-production-monitor`, `ui-production-impact`) require consent state, masking, and a stated sampling rate. Deny the capability if those are missing.
5. **Scanner output is bounded.** `scripts/url_scan.py` describes "one synthetic fetch". Do not generalise its findings to population rates.
6. **Verify before claiming pass.** A step is "working" only after a `ui-journey-tester` run plus a matching `ui-regression-test` run. Mark everything else `NOT_RUN`, `BLOCKED`, or `INCONCLUSIVE`.
7. **Run the validator after SKILL.md or schema edits.** `python scripts/validate.py` must exit `0` before the change ships.
8. **Treat `KNOWN-LIMITATIONS.md` as load-bearing.** If a limit is lifted by the change, remove it in the same commit. If a new limit appears, add it.

The orchestrator contract, routing, inputs and outputs are defined in `SKILL.md`. The security and privacy controls are in `SECURITY.md`.
