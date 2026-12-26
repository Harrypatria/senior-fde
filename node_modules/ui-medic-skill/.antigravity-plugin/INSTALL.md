# Installing ui-medic-skill in Antigravity

1. `npm install ui-medic-skill` (or `git clone https://github.com/Harrypatria/ui-medic-skill`).
2. Point Antigravity at this directory as a local plugin, or copy `plugin.json` into your Antigravity plugins folder.
3. Keep `AGENTS.md` at the repository root. Antigravity reads it for the operating contract (orchestrator first, severity through `ui-severity-engine`, `ui-autofix` only with written permission).
4. In a session, read `SKILL.md` first, then invoke the subskills the orchestrator picks from `skills/`.
5. Before claiming a change is done, run `python scripts/validate.py` (must exit 0) and `python scripts/benchmark.py` (precision and recall must stay at 1.0).

The skills bundle is the same `./skills/` directory every other harness uses, so no fork is needed.
