#!/usr/bin/env python3
# Deterministic Spec Gate & State-Machine Enforcer for senior-fde.
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

VALID_MERMAID_HEADERS = (
    "flowchart",
    "graph",
    "sequenceDiagram",
    "classDiagram",
    "erDiagram",
    "stateDiagram",
)

PHASE_ORDER = [
    "01-DISCOVERY",
    "02-RECON",
    "03-BRD",
    "04-SRD",
    "05-UML",
    "06-PLAN",
    "07-MVP",
    "08-VERIFY",
    "09-HANDOFF",
    "COMPLETED",
]


def check_state_transition(docs_dir: Path, target_phase: str) -> list[str]:
    errors: list[str] = []
    state_file = docs_dir / "STATE.md"
    if not state_file.exists():
        errors.append(f"State violation: {state_file} missing; cannot enter {target_phase}.")
        return errors

    text = state_file.read_text(encoding="utf-8")
    match = re.search(r"Current Phase\*\*:\s*([0-9]{2}-[A-Z]+|COMPLETED)", text)
    if not match:
        match = re.search(r"Current Phase:\s*([0-9]{2}-[A-Z]+|COMPLETED)", text)
    if not match:
        # SKILL.md files write `Phase: 0X-NAME`
        match = re.search(
            r"^\s*(?:[-*]\s*)?Phase:\s*([0-9]{2}-[A-Z]+|COMPLETED)", text, re.MULTILINE
        )
    if not match:
        errors.append(f"State violation: could not parse Current Phase in {state_file}.")
        return errors

    current = match.group(1)
    if current not in PHASE_ORDER or target_phase not in PHASE_ORDER:
        errors.append(
            f"State violation: unrecognized phase '{current}' -> '{target_phase}'."
        )
        return errors

    cur_idx = PHASE_ORDER.index(current)
    tgt_idx = PHASE_ORDER.index(target_phase)
    required_min = max(0, tgt_idx - 1)
    if cur_idx < required_min and current != "COMPLETED":
        errors.append(
            f"Illegal phase jump blocked: STATE.md is at '{current}', "
            f"cannot enter '{target_phase}' (need at least {PHASE_ORDER[required_min]})."
        )
    return errors


def check_sys_in_plan(docs_dir: Path) -> list[str]:
    """Every SYS-XX in SRD.md must appear in PLAN.md.

    Catches the case where a SYS line is declared in SRD but never scheduled into
    any PLAN wave (and therefore never implemented). First surfaced by the
    retail-supply-risk SYS-04 worker gap.
    """
    srd = docs_dir / "SRD.md"
    plan = docs_dir / "PLAN.md"
    if not srd.exists() or not plan.exists():
        return []
    srd_sys = set(re.findall(r"\bSYS-\d+\b", srd.read_text(encoding="utf-8")))
    plan_sys = set(re.findall(r"\bSYS-\d+\b", plan.read_text(encoding="utf-8")))
    missing = sorted(srd_sys - plan_sys)
    if missing:
        return [
            f"PLAN gap: {', '.join(missing)} declared in SRD.md but absent from PLAN.md."
        ]
    return []


_PASS_RE = re.compile(r"\bPASS(?:ED)?\b")


def check_req_in_verification(docs_dir: Path) -> list[str]:
    """Every REQ-XX in BRD.md must appear in VERIFICATION.md on a line that says PASS.

    A missing VERIFICATION.md is reported by check_completion_evidence.
    """
    vfile = docs_dir / "VERIFICATION.md"
    if not vfile.exists():
        return []
    text = vfile.read_text(encoding="utf-8")
    brd_reqs = set(re.findall(r"\bREQ-\d+\b", (docs_dir / "BRD.md").read_text(encoding="utf-8")))
    verified = set(re.findall(r"\bREQ-\d+\b", text))
    errors: list[str] = []
    missing = sorted(brd_reqs - verified)
    if missing:
        errors.append(
            f"Verification gap: {', '.join(missing)} declared in BRD.md but absent from VERIFICATION.md."
        )
    lines = text.splitlines()
    no_pass = [
        req
        for req in sorted(brd_reqs & verified)
        if not any(re.search(rf"\b{req}\b", ln) and _PASS_RE.search(ln) for ln in lines)
    ]
    if no_pass:
        errors.append(
            f"Verification gap: {', '.join(no_pass)} in VERIFICATION.md without a PASS verdict."
        )
    return errors


_RATE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:req\s*/\s*min|/\s*min|per\s+minute)", re.IGNORECASE)


def check_rate_limit_consistency(docs_dir: Path) -> list[str]:
    """Flag suspicious rate-limit drift across BRD, SRD, PLAN.

    Policy: two distinct values are legitimate (one external ceiling, one worker
    rate). Three or more values across BRD+SRD+PLAN indicates spec drift and is
    rejected. First surfaced as finding #10 on retail-supply-risk (15 / 18 / 20).
    """
    seen: set[str] = set()
    for name in ("BRD.md", "SRD.md", "PLAN.md"):
        p = docs_dir / name
        if not p.exists():
            continue
        for match in _RATE_RE.findall(p.read_text(encoding="utf-8")):
            seen.add(match)
    if len(seen) >= 3:
        return [
            f"Rate-limit spec drift: {sorted(seen)} distinct '/min' values across "
            f"BRD/SRD/PLAN (expected at most two: external ceiling and worker rate)."
        ]
    return []


# Matches "[FAIL]", a "| FAIL |" table cell, and "**Status|Overall**: FAIL".
_FAIL_RE = re.compile(
    r"\[FAIL\]|\|\s*\**FAIL\**\s*(?=\|)|\*\*(?:Status|Overall)\*\*:\s*FAIL\b"
)


def check_completion_evidence(docs_dir: Path) -> list[str]:
    """Only runs when target phase is 09-HANDOFF or COMPLETED.

    VERIFICATION.md must exist and must carry at least one `[PASS]` row AND must
    not carry any FAIL verdict or `deferred` / `TBD` / `pending` markers in its
    acceptance claims.
    Guards against the retail-supply-risk pattern: COMPLETED declared on a
    VERIFICATION.md that only said "Runtime eval: deferred".
    """
    vfile = docs_dir / "VERIFICATION.md"
    if not vfile.exists() or vfile.stat().st_size == 0:
        return [f"Completion gate: {vfile} is missing or empty."]
    text = vfile.read_text(encoding="utf-8")
    errors: list[str] = []
    marker = re.search(r"\b(?:deferred|tbd|pending)\b", text, re.IGNORECASE)
    if marker:
        errors.append(
            f"Completion gate: VERIFICATION.md still contains '{marker.group()}'. "
            f"Replace with a [PASS] or [FAIL] row before advancing to 09-HANDOFF."
        )
    if _FAIL_RE.search(text):
        errors.append(
            "Completion gate: VERIFICATION.md still reports FAIL. "
            "Fix the requirement and re-run verification before 09-HANDOFF."
        )
    if "[PASS]" not in text:
        errors.append(
            "Completion gate: VERIFICATION.md has no [PASS] rows; "
            "runtime evidence per REQ-XX is required."
        )
    return errors


def validate_docs(
    docs_dir: Path, target_phase: str | None = None
) -> tuple[bool, list[str], int]:
    errors: list[str] = []

    if target_phase:
        errors.extend(check_state_transition(docs_dir, target_phase))

    required_files = [
        docs_dir / "BRD.md",
        docs_dir / "SRD.md",
        docs_dir / "PLAN.md",
        docs_dir / "uml" / "use-case.mmd",
        docs_dir / "uml" / "data-model.mmd",
        docs_dir / "uml" / "activity-flow.mmd",
    ]

    for artifact in required_files:
        if not artifact.exists() or artifact.stat().st_size == 0:
            errors.append(f"Missing or empty required artifact: {artifact}")

    if any("Missing or empty" in e for e in errors):
        return False, errors, 0

    brd_text = (docs_dir / "BRD.md").read_text(encoding="utf-8")
    srd_text = (docs_dir / "SRD.md").read_text(encoding="utf-8")
    brd_reqs = set(re.findall(r"\bREQ-\d+\b", brd_text))
    srd_reqs = set(re.findall(r"\bREQ-\d+\b", srd_text))

    if not brd_reqs:
        errors.append(
            f"{docs_dir / 'BRD.md'} contains no requirement IDs (expected REQ-01, ...)."
        )

    missing_in_srd = sorted(brd_reqs - srd_reqs)
    if missing_in_srd:
        errors.append(
            f"Traceability gap: {', '.join(missing_in_srd)} found in BRD.md but missing in SRD.md."
        )

    errors.extend(check_sys_in_plan(docs_dir))
    errors.extend(check_rate_limit_consistency(docs_dir))

    if target_phase in ("09-HANDOFF", "COMPLETED"):
        errors.extend(check_completion_evidence(docs_dir))
        errors.extend(check_req_in_verification(docs_dir))

    uml_dir = docs_dir / "uml"
    if uml_dir.is_dir():
        for mmd_path in sorted(uml_dir.glob("*.mmd")):
            lines = [
                ln.strip()
                for ln in mmd_path.read_text(encoding="utf-8").splitlines()
                if ln.strip() and not ln.strip().startswith("%%")
            ]
            if not lines or not any(lines[0].startswith(h) for h in VALID_MERMAID_HEADERS):
                header = lines[0] if lines else "EMPTY"
                errors.append(f"Invalid Mermaid diagram header in {mmd_path}: '{header}'")

    return len(errors) == 0, errors, len(brd_reqs)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate senior-fde specs and phase gates.")
    parser.add_argument("--docs-dir", default="docs", help="Path to specification directory")
    parser.add_argument("--target-phase", default=None, help="Enforce state machine readiness")
    args = parser.parse_args()

    ok, errors, req_count = validate_docs(Path(args.docs_dir), args.target_phase)
    if not ok:
        for err in errors:
            print(f"[FAIL] {err}")
        return 1

    print(
        f"[PASS] Spec Gate verified: {req_count} BRD requirements traced to SRD, "
        f"PLAN.md present, and 3 UML diagrams validated."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
