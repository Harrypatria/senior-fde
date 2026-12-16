#!/usr/bin/env bash
set -euo pipefail

mkdir -p .agents .claude
rm -rf .agents/skills .claude/skills

if ln -sfn ../skills .agents/skills 2>/dev/null && ln -sfn ../skills .claude/skills 2>/dev/null; then
  printf "[OK] senior-fde skills symlinked into .agents/skills and .claude/skills.\n"
else
  cp -a skills .agents/skills
  cp -a skills .claude/skills
  printf "[OK] senior-fde skills copied into .agents/skills and .claude/skills (symlink unavailable).\n"
fi

chmod +x skills/senior-fde-recon/scripts/probe_env.py \
  skills/senior-fde-mvp/scripts/validate_spec.py \
  skills/senior-fde-verify/scripts/smoke_test.py \
  skills/senior-fde-eval/scripts/eval_triggers.py \
  examples/heavy-fleet-ttf/mvp/simulate_eval.py \
  examples/heavy-fleet-ttf/mvp/run_simulation.py 2>/dev/null || true

printf "[OK] Executable bits set on probe_env.py, validate_spec.py, smoke_test.py, eval_triggers.py, simulate_eval.py, run_simulation.py.\n"
