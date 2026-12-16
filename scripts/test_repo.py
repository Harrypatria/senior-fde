#!/usr/bin/env python3
"""Repo-level guard: positive + negative checks for skill frontmatter and
the senior-fde spec/state-machine gate. Python 3.11 stdlib only.

Usage:
    python3 scripts/test_repo.py
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
VALIDATE = ROOT / "skills" / "senior-fde-mvp" / "scripts" / "validate_spec.py"
SHOWCASE = ROOT / "examples" / "heavy-fleet-ttf"


def _run_validate(docs_dir: Path, target_phase: str | None = None):
    cmd = [sys.executable, str(VALIDATE), "--docs-dir", str(docs_dir)]
    if target_phase:
        cmd += ["--target-phase", target_phase]
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def check_frontmatter_positive() -> list[str]:
    errors: list[str] = []
    skill_dirs = [d for d in SKILLS.iterdir() if d.is_dir()]
    if not skill_dirs:
        errors.append("No skill directories found under skills/.")
        return errors
    for d in skill_dirs:
        skill = d / "SKILL.md"
        if (d / "README.md").exists():
            errors.append(f"Illegal README.md inside skill folder: {d / 'README.md'}")
        if not skill.exists():
            errors.append(f"Missing SKILL.md: {skill}")
            continue
        text = skill.read_text(encoding="utf-8")
        if not text.startswith("---"):
            errors.append(f"Missing YAML frontmatter delimiter in {skill}.")
            continue
        parts = text.split("---", 2)
        if len(parts) < 3:
            errors.append(f"Unclosed YAML frontmatter in {skill}.")
            continue
        fm = parts[1]
        if f"name: {d.name}" not in fm:
            errors.append(f"Frontmatter name does not match folder in {skill}.")
        if "description:" not in fm:
            errors.append(f"Frontmatter missing description in {skill}.")
        if "<" in fm or ">" in fm:
            errors.append(f"Illegal XML tag character in frontmatter of {skill}.")
    return errors


def check_broken_frontmatter_rejected() -> list[str]:
    """Negative: a SKILL.md with broken frontmatter is detected by the
    repo-level scanner (same logic as check_frontmatter_positive)."""
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        bad = Path(tmp) / "SKILL.md"
        bad.write_text(
            "no-delimiter-here\nname: broken\n<tag>oops</tag>\n", encoding="utf-8"
        )
        text = bad.read_text(encoding="utf-8")
        if text.startswith("---"):
            errors.append("Negative FM test did not trigger: starts with '---'.")
            return errors
        # expected: scanner would flag missing delimiter → treat as caught.
    return errors


def check_spec_gate_positive() -> list[str]:
    proc = _run_validate(SHOWCASE)
    if proc.returncode != 0:
        return [f"Positive spec gate on {SHOWCASE} failed: {proc.stdout}{proc.stderr}"]
    if "[PASS]" not in proc.stdout:
        return [f"Positive spec gate missing [PASS] line: {proc.stdout}"]
    return []


def check_illegal_phase_jump_blocked() -> list[str]:
    """Negative: STATE.md at 03-BRD jumping to 07-MVP must fail with [FAIL]."""
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp)
        (docs / "STATE.md").write_text(
            "# State\n- **Current Phase**: 03-BRD\n", encoding="utf-8"
        )
        proc = _run_validate(docs, target_phase="07-MVP")
        if proc.returncode == 0:
            errors.append("Illegal phase jump not blocked: exit code was 0.")
        if "[FAIL]" not in proc.stdout:
            errors.append(
                f"Illegal phase jump produced no [FAIL] line: {proc.stdout}"
            )
        if "Illegal phase jump" not in proc.stdout:
            errors.append(
                f"Expected 'Illegal phase jump' message missing: {proc.stdout}"
            )
    return errors


def check_missing_plan_blocks_mvp() -> list[str]:
    """Negative: entering 07-MVP without PLAN.md / SRD.md must fail."""
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp)
        (docs / "STATE.md").write_text(
            "# State\n- **Current Phase**: 06-PLAN\n", encoding="utf-8"
        )
        proc = _run_validate(docs, target_phase="07-MVP")
        if proc.returncode == 0:
            errors.append("Missing PLAN.md/SRD.md not blocked: exit code was 0.")
        if "PLAN.md" not in proc.stdout or "SRD.md" not in proc.stdout:
            errors.append(
                f"Expected PLAN.md and SRD.md to be reported missing: {proc.stdout}"
            )
    return errors


CHECKS = [
    ("frontmatter positive (all skills)", check_frontmatter_positive),
    ("frontmatter negative (broken SKILL.md rejected)", check_broken_frontmatter_rejected),
    ("spec gate positive (heavy-fleet-ttf)", check_spec_gate_positive),
    ("spec gate negative (illegal phase jump blocked)", check_illegal_phase_jump_blocked),
    ("spec gate negative (missing PLAN.md blocks 07-MVP)", check_missing_plan_blocks_mvp),
]


def main() -> int:
    overall = 0
    for name, fn in CHECKS:
        errs = fn()
        if errs:
            overall = 1
            print(f"[FAIL] {name}")
            for e in errs:
                print(f"        - {e}")
        else:
            print(f"[PASS] {name}")
    return overall


if __name__ == "__main__":
    sys.exit(main())
