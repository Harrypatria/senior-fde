# Contributing to ui-medic-skill

Thanks for your interest. UI Medic is an evidence-led skill pack for inspecting, diagnosing, repairing and continuously validating web applications, so every pull request must ship with the evidence that proves its claim. Pick the shape that matches your change and follow it before opening a PR.

## Before you start

- Read the top-level [`SKILL.md`](SKILL.md) so you know where in the orchestrator your change belongs.
- Read [`AGENTS.md`](AGENTS.md) if your change touches how agent harnesses invoke the skills.
- Read [`SECURITY.md`](SECURITY.md) before anything that touches `ui-autofix`, telemetry, or scanner behaviour.
- Open an issue for anything that would change public surface (schema fields, `ui-severity-engine` scale, scanner anti-claims, finding `evidence_type` enum). Small internal fixes don't need one.

## PR shapes

### 1. New or edited `skills/*/SKILL.md`

- Frontmatter must have `name` and `description`. `name` must match the directory in kebab-case.
- `When to invoke` must name concrete triggers and anti-triggers. The stub `Use for: ...` is rejected by the validator.
- `Workflow` must reference the schema field or external tool it produces evidence for, not generic steps.
- Run before pushing:
  ```bash
  python scripts/validate.py
  ```
  Must exit `0`.

### 2. Schema change under `schemas/`

- Preserve `additionalProperties: false` at the top level; vendor fields go under `vendor_properties`.
- Every schema change must ship with an updated example under `examples/` that validates, and a matching line in `CHANGELOG.md`.
- Run before pushing:
  ```bash
  python scripts/validate.py
  ```
  Must exit `0` and list the new example.

### 3. Script change under `scripts/`

- Python 3.11 **stdlib only** unless the dependency is already in `scripts/requirements.txt`.
- Deterministic: same input → same output, no network calls in validators, no wall-clock in asserts.
- If the script emits a finding or a telemetry event, the output must validate against the matching schema.
- Add a check to `scripts/validate.py` if the change introduces a new failure mode.

### 4. Docs or template change (`docs/`, `templates/`, `README.md`, `KNOWN-LIMITATIONS.md`, `CHANGELOG.md`)

- Keep claims aligned with what the code actually does. If a limitation disappears, remove it from `KNOWN-LIMITATIONS.md` in the same PR.
- Don't add images outside `assets/`; prefer tables and code blocks so the diff stays reviewable.

## PR checklist

Every PR must include:

- [ ] A one-line summary that names the shape above.
- [ ] Output of `python scripts/validate.py` pasted into the PR body.
- [ ] No unrelated reformatting (keeps review fast).
- [ ] A matching entry in `CHANGELOG.md` (`## Unreleased`) if the change affects users or agents.
- [ ] A matching entry in `KNOWN-LIMITATIONS.md` if the change lifts, adds, or reshapes a limit.

## Code of conduct

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Security

If you've found something that looks like a security issue, do **not** open a public issue. Follow [SECURITY.md](SECURITY.md) instead.
