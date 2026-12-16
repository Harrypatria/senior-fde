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
