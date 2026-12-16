# Senior FDE — Agent Harness Instructions

When starting any customer deployment, industrial workflow, or prototype in this repository:

1. Always invoke `using-senior-fde` first before writing application code.
2. Persist phase state in `docs/STATE.md` across every transition:
   `01-DISCOVERY -> 02-RECON -> 03-BRD -> 04-SRD -> 05-UML -> 06-PLAN -> 07-MVP -> 08-VERIFY -> 09-HANDOFF`.
3. Never scaffold `mvp/` until `docs/PLAN.md` exists and
   `python3 skills/senior-fde-mvp/scripts/validate_spec.py --target-phase 07-MVP` exits with code `0`.
4. Never declare completion without runtime evidence recorded in `docs/VERIFICATION.md`.
5. After any edit under `skills/*/SKILL.md`, run `python3 skills/senior-fde-eval/scripts/eval_triggers.py`
   and confirm it exits `0` before shipping.
