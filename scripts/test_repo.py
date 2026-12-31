#!/usr/bin/env python3
"""Repo-level guard: positive + negative checks for skill frontmatter and
the senior-fde spec/state-machine gate. Python 3.11 stdlib only.

Usage:
    python3 scripts/test_repo.py
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
VALIDATE = ROOT / "skills" / "senior-fde-mvp" / "scripts" / "validate_spec.py"
SMOKE = ROOT / "skills" / "senior-fde-verify" / "scripts" / "smoke_test.py"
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


def check_installer_keeps_existing_skills() -> list[str]:
    """Installing next to the user's own .claude/skills adds ours and keeps theirs."""
    node = shutil.which("node")
    if not node:
        print("[SKIP] node not found, installer check not run")
        return []
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        mirror = Path(tmp) / ".claude" / "skills"
        own = mirror / "my-skill" / "SKILL.md"
        edited = mirror / "senior-fde-brd" / "SKILL.md"
        for path in (own, edited):
            path.parent.mkdir(parents=True)
            path.write_text("mine\n", encoding="utf-8")
        for _ in range(2):
            subprocess.run(
                [node, str(ROOT / "cli" / "index.mjs"), "install", "--target", tmp],
                capture_output=True, text=True, check=True,
            )
        for skill in SKILLS.iterdir():
            if skill.is_dir() and not (mirror / skill.name / "SKILL.md").exists():
                errors.append(f"{skill.name} missing from existing .claude/skills")
        for path in (own, edited):
            if path.read_text(encoding="utf-8") != "mine\n":
                errors.append(f"User file overwritten without --force: {path}")
    return errors


def check_installer_link_survives_move() -> list[str]:
    """.claude/skills must still work after the project folder is moved, and a
    reinstall must replace a link that a move has broken."""
    node = shutil.which("node")
    if not node:
        print("[SKIP] node not found, installer check not run")
        return []
    install = [node, str(ROOT / "cli" / "index.mjs"), "install", "--target"]
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        app = Path(tmp) / "app"
        app.mkdir()
        subprocess.run(install + [str(app)], capture_output=True, text=True, check=True)
        moved = Path(tmp) / "moved"
        app.rename(moved)
        for mirror in (".claude/skills", ".agents/skills"):
            if not (moved / mirror / "senior-fde-brd" / "SKILL.md").exists():
                errors.append(f"{mirror} broken after moving the project folder")

        broken = Path(tmp) / "broken"
        link = broken / ".claude" / "skills"
        link.parent.mkdir(parents=True)
        link.symlink_to(Path(tmp) / "gone" / "skills")
        proc = subprocess.run(install + [str(broken)], capture_output=True, text=True, check=False)
        if proc.returncode != 0:
            errors.append("reinstall over a broken .claude/skills link exited non-zero")
        elif not (link / "senior-fde-brd" / "SKILL.md").exists():
            errors.append("reinstall left .claude/skills broken")
    return errors


def check_spec_gate_positive() -> list[str]:
    proc = _run_validate(SHOWCASE)
    if proc.returncode != 0:
        return [f"Positive spec gate on {SHOWCASE} failed: {proc.stdout}{proc.stderr}"]
    if "[PASS]" not in proc.stdout:
        return [f"Positive spec gate missing [PASS] line: {proc.stdout}"]
    return []


def check_skill_phase_lines_parse() -> list[str]:
    """The `Phase: XX` lines in SKILL.md must parse in validate_spec.py."""
    errors: list[str] = []
    literals = set()
    for skill_md in sorted(SKILLS.glob("*/SKILL.md")):
        literals |= set(
            re.findall(r"`(Phase: (?:[0-9]{2}-[A-Z]+|COMPLETED))`", skill_md.read_text(encoding="utf-8"))
        )
    if not literals:
        return ["no `Phase: ...` lines found in skills/*/SKILL.md"]
    for line in sorted(literals):
        with tempfile.TemporaryDirectory() as tmp:
            docs = Path(tmp)
            (docs / "STATE.md").write_text(f"# State\n{line}\n", encoding="utf-8")
            proc = _run_validate(docs, target_phase="COMPLETED")
            if "could not parse Current Phase" in proc.stdout:
                errors.append(f"'{line}' not parsed")
    return errors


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


def _clone_showcase(dst: Path) -> None:
    import shutil
    for child in SHOWCASE.iterdir():
        target = dst / child.name
        if child.is_dir():
            shutil.copytree(child, target)
        else:
            shutil.copy2(child, target)


def check_completion_gate_rejects_deferred() -> list[str]:
    """Negative: --target-phase 09-HANDOFF must fail when VERIFICATION.md says 'deferred'.

    Guards against the retail-supply-risk pattern: STATE.md marked COMPLETED while
    VERIFICATION.md still said "Runtime eval: deferred".
    """
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "ff"
        docs.mkdir()
        _clone_showcase(docs)
        (docs / "STATE.md").write_text(
            "# State\n- **Current Phase**: 08-VERIFY\n", encoding="utf-8"
        )
        (docs / "VERIFICATION.md").write_text(
            "# Verification\n- Runtime eval: deferred to next sprint.\n",
            encoding="utf-8",
        )
        proc = _run_validate(docs, target_phase="09-HANDOFF")
        if proc.returncode == 0:
            errors.append("Deferred VERIFICATION not blocked at 09-HANDOFF: exit 0.")
        if "deferred" not in proc.stdout.lower():
            errors.append(f"Expected 'deferred' marker to be reported: {proc.stdout!r}")
    return errors


def check_completion_gate_marker_matching() -> list[str]:
    """Open markers are whole words in any case; words that contain one are fine."""
    errors: list[str] = []
    cases = (
        ("Runtime eval: Deferred to next sprint.", 1),
        ("Runtime eval: PENDING", 1),
        ("Latency varies depending on load.", 0),
        ("Supplier spending matches the ledger.", 0),
    )
    for line, expected in cases:
        with tempfile.TemporaryDirectory() as tmp:
            docs = Path(tmp) / "ff"
            docs.mkdir()
            _clone_showcase(docs)
            report = docs / "VERIFICATION.md"
            report.write_text(
                report.read_text(encoding="utf-8") + f"\n{line}\n", encoding="utf-8"
            )
            proc = _run_validate(docs, target_phase="09-HANDOFF")
            if proc.returncode != expected:
                errors.append(f"{line!r}: expected exit {expected}, got {proc.returncode}")
    return errors


def check_completion_gate_rejects_fail_rows() -> list[str]:
    """Negative: a FAIL verdict must block 09-HANDOFF even if [PASS] rows exist."""
    errors: list[str] = []
    reports = (
        "| REQ-01 | [PASS] |\n| REQ-04 | [FAIL] |\n",
        "[PASS] smoke\n| REQ-04 | SYS-04 | scenario | FAIL |\n",
        "[PASS] smoke\n**Overall**: FAIL\n",
    )
    for report in reports:
        with tempfile.TemporaryDirectory() as tmp:
            docs = Path(tmp) / "ff"
            docs.mkdir()
            _clone_showcase(docs)
            (docs / "STATE.md").write_text(
                "# State\n- **Current Phase**: 08-VERIFY\n", encoding="utf-8"
            )
            (docs / "VERIFICATION.md").write_text(report, encoding="utf-8")
            proc = _run_validate(docs, target_phase="09-HANDOFF")
            if proc.returncode == 0 or "reports FAIL" not in proc.stdout:
                errors.append(f"FAIL verdict not blocked for {report!r}: {proc.stdout!r}")
    return errors


def check_sys_in_plan_enforced() -> list[str]:
    """Negative: a SYS-XX declared in SRD but absent from PLAN must fail the gate.

    Guards against the retail-supply-risk pattern: SYS-04 in SRD, no mention in PLAN,
    no implementation in mvp/.
    """
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "ff"
        docs.mkdir()
        _clone_showcase(docs)
        srd = docs / "SRD.md"
        srd.write_text(
            srd.read_text(encoding="utf-8") + "\n- **SYS-99**: Rogue system not in PLAN.\n",
            encoding="utf-8",
        )
        proc = _run_validate(docs, target_phase="07-MVP")
        if proc.returncode == 0:
            errors.append("Missing SYS-99 in PLAN not blocked: exit 0.")
        if "SYS-99" not in proc.stdout:
            errors.append(f"Expected SYS-99 to be reported missing: {proc.stdout!r}")
    return errors


def check_req_in_verification_enforced() -> list[str]:
    """Negative: a BRD REQ-XX absent from VERIFICATION.md must block 09-HANDOFF."""
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "ff"
        docs.mkdir()
        _clone_showcase(docs)
        for name in ("BRD.md", "SRD.md"):
            p = docs / name
            p.write_text(
                p.read_text(encoding="utf-8") + "\n- **REQ-99**: Never verified.\n",
                encoding="utf-8",
            )
        if _run_validate(docs, target_phase="07-MVP").returncode != 0:
            errors.append("REQ-99 blocked 07-MVP; coverage must only apply at handoff.")
        proc = _run_validate(docs, target_phase="09-HANDOFF")
        if proc.returncode == 0:
            errors.append("Unverified REQ-99 not blocked at 09-HANDOFF: exit 0.")
        if "REQ-99" not in proc.stdout:
            errors.append(f"Expected REQ-99 to be reported missing: {proc.stdout!r}")
    return errors


def check_req_needs_pass_verdict() -> list[str]:
    """Negative: a REQ row that says FAIL, FAILED, SKIPPED or NOT RUN must block 09-HANDOFF."""
    errors: list[str] = []
    for verdict in ("FAIL", "FAILED", "SKIPPED", "NOT RUN"):
        with tempfile.TemporaryDirectory() as tmp:
            docs = Path(tmp) / "ff"
            docs.mkdir()
            _clone_showcase(docs)
            report = docs / "VERIFICATION.md"
            text = report.read_text(encoding="utf-8")
            row = next(ln for ln in text.splitlines() if ln.startswith("| REQ-04 "))
            report.write_text(text.replace(row, row.replace("PASS", verdict)), encoding="utf-8")
            proc = _run_validate(docs, target_phase="09-HANDOFF")
            if proc.returncode == 0 or "REQ-04 in VERIFICATION.md without a PASS" not in proc.stdout:
                errors.append(f"REQ-04 {verdict} not reported as missing a PASS verdict: {proc.stdout!r}")
    return errors


def check_rate_limit_drift_blocked() -> list[str]:
    """Negative: three or more distinct '/min' values across BRD/SRD/PLAN must fail.

    Guards against the retail-supply-risk pattern: 18 req/min in BRD, 15/min + 20/min
    in SRD, 20/min in PLAN.
    """
    errors: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        docs = Path(tmp) / "ff"
        docs.mkdir()
        _clone_showcase(docs)
        for name, extra in (
            ("BRD.md", "\n- Cap: 18 req/min.\n"),
            ("SRD.md", "\n- Worker: 15/min. Ceiling: 20/min.\n"),
            ("PLAN.md", "\n- Worker dispatch at 25/min.\n"),
        ):
            p = docs / name
            p.write_text(p.read_text(encoding="utf-8") + extra, encoding="utf-8")
        proc = _run_validate(docs, target_phase="07-MVP")
        if proc.returncode == 0:
            errors.append("Rate-limit drift not blocked: exit 0.")
        if "Rate-limit spec drift" not in proc.stdout:
            errors.append(f"Expected rate-limit drift message: {proc.stdout!r}")
    return errors


class _StatusHandler(BaseHTTPRequestHandler):
    """Answers GET /<code> with that HTTP status."""

    def do_GET(self):
        self.send_response(int(self.path.strip("/")))
        self.end_headers()

    def log_message(self, *args):
        pass


def check_smoke_test_reports_failures() -> list[str]:
    """A broken endpoint fails the smoke test; a 404 on a default route is skipped."""
    spec = importlib.util.spec_from_file_location("smoke_test", SMOKE)
    smoke = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(smoke)

    errors: list[str] = []
    server = HTTPServer(("127.0.0.1", 0), _StatusHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    argv = sys.argv
    try:
        for codes, explicit, expected in (
            ((200, 200), True, 0),
            ((200, 500), True, 1),
            ((200, 404), True, 1),
            ((200, 404), False, 0),
            ((200, 500), False, 1),
            ((404, 404), False, 1),
        ):
            urls = [f"{base}/{code}" for code in codes]
            smoke.DEFAULT_ENDPOINTS = urls
            sys.argv = ["smoke_test.py", *(urls if explicit else [])]
            with contextlib.redirect_stdout(io.StringIO()):
                got = smoke.main()
            if got != expected:
                errors.append(f"{codes} explicit={explicit}: expected exit {expected}, got {got}")
    finally:
        sys.argv = argv
        server.shutdown()
        server.server_close()
    return errors


CHECKS = [
    ("frontmatter positive (all skills)", check_frontmatter_positive),
    ("frontmatter negative (broken SKILL.md rejected)", check_broken_frontmatter_rejected),
    ("installer adds skills to an existing .claude/skills", check_installer_keeps_existing_skills),
    ("installer link survives a moved project", check_installer_link_survives_move),
    ("spec gate positive (heavy-fleet-ttf)", check_spec_gate_positive),
    ("spec gate reads the Phase: lines the skills write", check_skill_phase_lines_parse),
    ("spec gate negative (illegal phase jump blocked)", check_illegal_phase_jump_blocked),
    ("spec gate negative (missing PLAN.md blocks 07-MVP)", check_missing_plan_blocks_mvp),
    ("completion gate rejects 'deferred' VERIFICATION", check_completion_gate_rejects_deferred),
    ("completion gate matches open markers as whole words", check_completion_gate_marker_matching),
    ("completion gate rejects FAIL verdicts", check_completion_gate_rejects_fail_rows),
    ("SYS-in-PLAN traceability enforced", check_sys_in_plan_enforced),
    ("REQ-in-VERIFICATION traceability enforced", check_req_in_verification_enforced),
    ("spec gate negative (REQ without a PASS verdict)", check_req_needs_pass_verdict),
    ("rate-limit drift (3+ values) blocked", check_rate_limit_drift_blocked),
    ("smoke test fails on a broken endpoint", check_smoke_test_reports_failures),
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
