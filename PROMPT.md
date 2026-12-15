# Validation & Expansion Prompt for AI Coding Agents

Copy and paste the prompt below into an AI coding agent (Claude Code, OpenAI Codex CLI, Gemini CLI, or OpenCode) inside this repository.

```text
You are auditing and expanding the senior-fde repository. Execute the following five tasks in strict order without skipping verification gates:

1. Audit Skill Compliance (agentskills.io & Multi-Harness):
   - Inspect every directory in skills/*/ and verify:
     a) Every skill directory contains SKILL.md (exact case) with valid YAML frontmatter (name matching folder name in kebab-case, description specifying WHAT + WHEN + negative triggers, and zero XML < > tags).
     b) No README.md exists inside any skills/*/ subfolder.
     c) Run bash setup.sh and verify .agents/skills and .claude/skills symlinks resolve cleanly.
     d) Copy examples/heavy-fleet-ttf/ to docs/, run python3 skills/senior-fde-mvp/scripts/validate_spec.py, verify [PASS], and remove the temporary docs/ copy.

2. Expand / harden the Showcase MVP (examples/heavy-fleet-ttf/mvp/):
   - Confirm kaplan_meier.py, db.py, main.py, worker.py, and static/index.html implement SYS-01..SYS-05 from SRD.md.
   - Add any missing acceptance tests described in PLAN.md and VERIFICATION.md.

3. Run Multi-Step Simulation & Eval Verification:
   - Start the FastAPI server on port 8000 and prove:
     a) Right-censored Kaplan-Meier T50 accuracy (SEVERE_DUTY median TTF < STANDARD_DUTY median TTF).
     b) Regime shift and RUL drop below 240h on high vibration (> 4.5 mm/s) or high oil temperature (> 82.0 C).
     c) Idempotent suppression of duplicate work orders when 8 identical critical packets are replayed.
     d) Rate-limit backoff and circuit-breaker trip (attempts <= 3) when /mock-erp/work-orders returns HTTP 429.
   - Record exact commands and observed outputs in examples/heavy-fleet-ttf/VERIFICATION.md.

4. Generate / refresh Customer Handoff Package:
   - Follow skills/senior-fde-handoff/SKILL.md for examples/heavy-fleet-ttf/HANDOFF.md (3-minute demo script + Phase-2 hardening roadmap).

5. Add Automated CI Skill Linter (.github/workflows/validate-skills.yml):
   - Create a GitHub Actions workflow that runs on every push/PR to validate SKILL.md frontmatter rules, check symlink health, and run validate_spec.py against examples/heavy-fleet-ttf/.
```
