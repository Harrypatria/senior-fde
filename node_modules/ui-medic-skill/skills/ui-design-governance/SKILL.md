---
name: ui-design-governance
description: Define and enforce product design system coherence.
---

# ui-design-governance

## Purpose
Define and enforce product design system coherence. This subskill is part of UI Medic and must follow the root `SKILL.md` operating contract.

## When to invoke
Invoke when:
- A design system exists or is being bootstrapped and visual drift is accumulating across routes.
- A rebrand, theme swap, or dark-mode rollout needs a token inventory first.
- Repeated findings from `ui-visual-audit` and `ui-responsive-audit` point at the same inconsistencies (same colour used 14 ways, 7 button variants) — promote the fix from component patches to token work.

Do **not** invoke when:
- A single component is wrong and is not reused elsewhere — fix locally, not through governance.
- The team has no token layer and no mandate to build one — recommend one and stop.

## Inputs
- Repository access (tokens file, theme config, component library).
- Design references (Figma styles/variables) where available.
- Live routes to sample for actual usage frequency.

## Workflow
1. Inventory raw values in the codebase: colours, type scale, spacing scale, radii, shadows, motion durations, z-indices. Count occurrences and group near-duplicates (e.g., `#2E7DF5`, `#2F7DF5`, `#2D7DF5`).
2. Inventory components: button variants, input states, dialog shapes. Flag variants that differ only in one property.
3. Propose a semantic token layer (`color.surface.primary`, `space.inline.sm`, `radius.control`) and map raw values into it. Preserve brand and domain requirements explicitly — do not flatten brand colours into a generic palette.
4. For every interactive element, require all states defined: default, hover, focus, active, disabled, error, loading, reduced-motion fallback. Missing states are findings.
5. Deliver a migration plan: which raw values collapse into which tokens, in what order, and which routes get the fix first. Do not require a full rewrite when a staged rollout works.
6. Record tradeoffs: a rejected consolidation (e.g., two near-identical blues kept apart because one is brand and one is state) is documented, not silently kept.

1. Confirm scope, access and safety constraints.
2. Inspect available evidence and identify what is missing.
3. Choose the least invasive method that can answer the task.
4. Execute only checks supported by available tools.
5. Record exact routes, environment, timestamps, conditions and tool coverage where relevant.
6. Separate observed, synthetic, telemetry-backed, inferred and unknown information.
7. Produce actionable findings with reproduction/evidence and confidence.
8. State limitations and the next discriminating test.

## Output contract
**Primary output:** Design tokens and governance report.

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
