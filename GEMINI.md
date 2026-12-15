# Senior FDE — Gemini CLI Context

Skills are located in `./skills/` (`using-senior-fde`, `senior-fde-discover`, `senior-fde-recon`, `senior-fde-brd`, `senior-fde-srd`, `senior-fde-uml`, `senior-fde-plan`, `senior-fde-mvp`, `senior-fde-verify`, `senior-fde-handoff`).

- Route all incoming build requests through `using-senior-fde`.
- Load only the active phase skill to stay within context budgets.
- Enforce `python3 skills/senior-fde-mvp/scripts/validate_spec.py --target-phase 07-MVP` prior to writing code in `mvp/`.
