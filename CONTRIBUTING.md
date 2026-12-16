# Contributing to senior-fde

Thanks for your interest. senior-fde is a strict spec-to-MVP methodology encoded as Agent Skills, so most pull requests fall into one of five shapes. Please read the shape that matches your change before opening a PR.

## Before you start

- Read the [Agent Skills Open Standard](https://agentskills.io/) and skim [`skills/using-senior-fde/SKILL.md`](skills/using-senior-fde/SKILL.md) so you know where in the phase pipeline your change belongs.
- Open an issue for anything that would change public surface (CLI flags, SKILL.md frontmatter schema, spec-gate exit codes). Small internal fixes don't need one.

## PR shapes

### 1. New or edited `SKILL.md`
- Frontmatter must have `name`, `description` (WHAT + WHEN + negative trigger), and a license line.
- `name` must match the directory in kebab-case.
- No XML tags inside frontmatter.
- Run before pushing:
  ```bash
  python3 scripts/test_repo.py
  python3 skills/senior-fde-eval/scripts/eval_triggers.py
  ```
  Both must exit `0`.

### 2. Script change under `skills/*/scripts/` or `scripts/`
- Python 3.11 **stdlib only**. No new deps.
- Keep scripts deterministic (same input → same output, no network, no clocks baked into test asserts).
- Add a corresponding check to [`scripts/test_repo.py`](scripts/test_repo.py) if your change introduces a new failure mode.

### 3. Showcase change (`examples/*/`)
- The spec gate must still pass: `python3 skills/senior-fde-mvp/scripts/validate_spec.py --docs-dir examples/<showcase> --target-phase 07-MVP` exits `0`.
- If you touched the MVP, re-run `python3 examples/heavy-fleet-ttf/mvp/run_simulation.py` and commit the regenerated `VERIFICATION.md`.

### 4. CLI / installer (`cli/index.mjs`, `package.json`)
- Node stdlib only; no npm dependencies.
- `node cli/index.mjs install --target /tmp/sfde-test` must complete without errors on a clean temp dir.

### 5. Docs or README polish
- Keep the Mermaid diagram in sync with the actual skill set.
- Don't add images; prefer code blocks and tables so the README stays diff-friendly.

## PR checklist

Every PR must include:

- [ ] A one-line summary that names the shape above.
- [ ] Output of the relevant checks (paste from your terminal).
- [ ] No unrelated reformatting (keeps review fast).
- [ ] A new or updated entry in the matching `CHANGELOG`-like paragraph in the README if your change affects users.

## Code of conduct

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Security

If you've found something that looks like a security issue, do **not** open a public issue. Follow [SECURITY.md](SECURITY.md) instead.
