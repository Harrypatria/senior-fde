"""Offline gates: skill presence, YAML frontmatter, validate_spec against showcase."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
SHOWCASE = ROOT / "examples" / "heavy-fleet-ttf"


def test_all_skills_have_skill_md():
    dirs = [d for d in SKILLS.iterdir() if d.is_dir()]
    assert dirs, "no skill directories"
    for d in dirs:
        skill = d / "SKILL.md"
        assert skill.exists(), f"missing {skill}"
        text = skill.read_text(encoding="utf-8")
        assert text.startswith("---"), f"{skill} missing YAML frontmatter"
        assert "name:" in text
        assert "description:" in text
        assert "<" not in text.split("---", 2)[1]  # no XML in frontmatter


def test_no_readme_inside_skills():
    for p in SKILLS.rglob("README.md"):
        raise AssertionError(f"README.md not allowed under skills/: {p}")


def test_validate_spec_on_showcase():
    cmd = [
        sys.executable,
        str(ROOT / "skills/senior-fde-mvp/scripts/validate_spec.py"),
        "--docs-dir",
        str(SHOWCASE),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "[PASS]" in proc.stdout


def test_validate_spec_phase_completed_allows_mvp():
    cmd = [
        sys.executable,
        str(ROOT / "skills/senior-fde-mvp/scripts/validate_spec.py"),
        "--docs-dir",
        str(SHOWCASE),
        "--target-phase",
        "07-MVP",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_kaplan_meier_unit():
    sys.path.insert(0, str(SHOWCASE))
    from mvp.kaplan_meier import fit_kaplan_meier

    result = fit_kaplan_meier([(2800, 1), (3400, 0), (4300, 1)])
    assert result["total_runs"] == 3
    assert result["censored_runs"] == 1
    assert result["median_ttf"] > 0


def test_probe_env_runs():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "skills/senior-fde-recon/scripts/probe_env.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert "manifests" in proc.stdout
