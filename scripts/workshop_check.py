#!/usr/bin/env python3
"""Papan milestone live session Senior FDE.

Jalankan dari root repositori:

    python3 scripts/workshop_check.py
    python3 scripts/workshop_check.py --expect M6

Exit code 0 berarti milestone yang diminta (atau seluruh papan, jika tanpa
--expect) sudah [PASS]. Exit code 1 berarti masih ada yang belum selesai.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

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

MERMAID_HEADERS = (
    "flowchart",
    "graph",
    "sequenceDiagram",
    "classDiagram",
    "erDiagram",
    "stateDiagram",
)

ROOT = Path(__file__).resolve().parents[1]


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def parse_phase(state_text: str) -> str | None:
    match = re.search(
        r"Current Phase\*\*:\s*([0-9]{2}-[A-Z]+|COMPLETED)",
        state_text,
    )
    if not match:
        match = re.search(
            r"Current Phase:\s*([0-9]{2}-[A-Z]+|COMPLETED)",
            state_text,
        )
    if not match:
        # SKILL.md files write `Phase: 0X-NAME`
        match = re.search(
            r"^\s*(?:[-*]\s*)?Phase:\s*([0-9]{2}-[A-Z]+|COMPLETED)",
            state_text,
            re.MULTILINE,
        )
    if not match:
        return None
    phase = match.group(1)
    if phase not in PHASE_ORDER:
        return None
    return phase


def phase_at_least(current: str | None, minimum: str) -> bool:
    if current is None:
        return False
    return PHASE_ORDER.index(current) >= PHASE_ORDER.index(minimum)


def mermaid_ok(path: Path) -> bool:
    lines = [
        ln.strip()
        for ln in read_text(path).splitlines()
        if ln.strip() and not ln.strip().startswith("%%")
    ]
    return bool(lines) and any(lines[0].startswith(h) for h in MERMAID_HEADERS)


def nonempty(path: Path, minimum: int = 80) -> bool:
    return path.exists() and path.stat().st_size >= minimum


class Board:
    def __init__(self, docs: Path) -> None:
        self.docs = docs
        self.state_path = docs / "STATE.md"
        self.state_text = read_text(self.state_path)
        self.phase = parse_phase(self.state_text)
        self.rows: list[tuple[str, str, str]] = []

    def add(self, code: str, status: str, detail: str) -> None:
        self.rows.append((code, status, detail))

    def status_of(self, code: str) -> str:
        for row_code, status, _detail in self.rows:
            if row_code == code:
                return status
        return "TODO"

    def passed(self, code: str) -> bool:
        return self.status_of(code) == "PASS"


def evaluate(docs: Path) -> Board:
    board = Board(docs)
    phase = board.phase

    skill = ROOT / "skills" / "using-senior-fde" / "SKILL.md"
    gate = ROOT / "skills" / "senior-fde-mvp" / "scripts" / "validate_spec.py"
    if skill.exists() and gate.exists():
        board.add("M0", "PASS", "Skill router dan spec gate ada di repo.")
    else:
        board.add("M0", "FAIL", "Buka Codespace dari fork repo senior-fde, lalu jalankan bash setup.sh.")

    discovery = docs / "DISCOVERY.md"
    if nonempty(discovery, 200) and phase_at_least(phase, "02-RECON"):
        board.add("M1", "PASS", f"DISCOVERY.md siap. Current Phase: {phase}.")
    elif nonempty(discovery, 200):
        board.add(
            "M1",
            "WAIT",
            "DISCOVERY.md ada, tetapi STATE.md belum berisi Current Phase: 02-RECON.",
        )
    else:
        board.add("M1", "FAIL", "docs/DISCOVERY.md belum ada atau masih terlalu pendek.")

    recon = docs / "RECON.md"
    if board.passed("M1") and nonempty(recon, 200) and phase_at_least(phase, "03-BRD"):
        board.add("M2", "PASS", f"RECON.md siap. Current Phase: {phase}.")
    elif not board.passed("M1"):
        board.add("M2", "LOCK", "Selesaikan M1 terlebih dahulu.")
    elif nonempty(recon, 200):
        board.add("M2", "WAIT", "RECON.md ada, tetapi Current Phase belum 03-BRD.")
    else:
        board.add("M2", "FAIL", "docs/RECON.md belum ada atau masih terlalu pendek.")

    brd = docs / "BRD.md"
    brd_text = read_text(brd)
    brd_reqs = set(re.findall(r"\bREQ-\d+\b", brd_text))
    if board.passed("M2") and brd_reqs and phase_at_least(phase, "04-SRD"):
        board.add("M3", "PASS", f"BRD memuat {', '.join(sorted(brd_reqs))}.")
    elif not board.passed("M2"):
        board.add("M3", "LOCK", "Selesaikan M2 terlebih dahulu.")
    elif brd_reqs:
        board.add("M3", "WAIT", "REQ-XX ada, tetapi Current Phase belum 04-SRD.")
    else:
        board.add("M3", "FAIL", "docs/BRD.md belum memuat ID REQ-01, REQ-02, ...")

    srd_text = read_text(docs / "SRD.md")
    srd_reqs = set(re.findall(r"\bREQ-\d+\b", srd_text))
    missing = sorted(brd_reqs - srd_reqs)
    if board.passed("M3") and brd_reqs and not missing and phase_at_least(phase, "05-UML"):
        board.add("M4", "PASS", "Semua REQ di BRD muncul di SRD.")
    elif not board.passed("M3"):
        board.add("M4", "LOCK", "Selesaikan M3 terlebih dahulu.")
    elif brd_reqs and not missing:
        board.add("M4", "WAIT", "Traceability REQ lengkap, tetapi Current Phase belum 05-UML.")
    elif missing:
        board.add("M4", "FAIL", "REQ yang belum ada di SRD: " + ", ".join(missing))
    else:
        board.add("M4", "FAIL", "docs/SRD.md belum memuat ID REQ.")

    uml_files = [
        docs / "uml" / "use-case.mmd",
        docs / "uml" / "data-model.mmd",
        docs / "uml" / "activity-flow.mmd",
    ]
    bad_uml = [str(p.relative_to(ROOT)) for p in uml_files if not mermaid_ok(p)]
    if board.passed("M4") and not bad_uml and phase_at_least(phase, "06-PLAN"):
        board.add("M5", "PASS", "Tiga diagram Mermaid valid. Current Phase: 06-PLAN atau lebih lanjut.")
    elif not board.passed("M4"):
        board.add("M5", "LOCK", "Selesaikan M4 terlebih dahulu.")
    elif bad_uml:
        board.add("M5", "FAIL", "Diagram belum valid: " + ", ".join(bad_uml))
    else:
        board.add("M5", "WAIT", "Diagram valid, tetapi Current Phase belum 06-PLAN.")

    plan = docs / "PLAN.md"
    if board.passed("M5") and nonempty(plan, 200) and phase_at_least(phase, "07-MVP"):
        sys.path.insert(0, str(ROOT / "skills" / "senior-fde-mvp" / "scripts"))
        try:
            import validate_spec  # type: ignore

            ok, errors, req_count = validate_spec.validate_docs(docs, "07-MVP")
        except Exception as exc:  # noqa: BLE001
            ok, errors, req_count = False, [str(exc)], 0
        if ok:
            board.add(
                "M6",
                "PASS",
                f"Spec gate 07-MVP lulus. {req_count} REQ tertelusur. Kode mvp/ boleh ditulis.",
            )
        else:
            board.add("M6", "FAIL", errors[0] if errors else "validate_spec gagal.")
    elif not board.passed("M5"):
        board.add("M6", "LOCK", "Selesaikan M5 terlebih dahulu.")
    elif nonempty(plan, 200):
        board.add("M6", "WAIT", "PLAN.md ada, tetapi Current Phase belum 07-MVP.")
    else:
        board.add("M6", "FAIL", "docs/PLAN.md belum ada. Jangan membuat folder mvp/.")

    mvp_main = ROOT / "mvp" / "main.py"
    mvp_readme = ROOT / "mvp" / "README.md"
    if board.passed("M6") and mvp_main.exists() and nonempty(mvp_readme, 40):
        if phase_at_least(phase, "08-VERIFY"):
            board.add("M7", "PASS", "mvp/main.py dan mvp/README.md ada. Lanjut verifikasi runtime.")
        else:
            board.add(
                "M7",
                "WAIT",
                "Kode MVP ada. Minta agent mengubah Current Phase menjadi 08-VERIFY setelah server menyala.",
            )
    elif not board.passed("M6"):
        board.add("M7", "LOCK", "Spec gate M6 harus [PASS] sebelum mvp/ dibuat.")
    else:
        board.add("M7", "FAIL", "mvp/main.py atau mvp/README.md belum ada.")

    verification = docs / "VERIFICATION.md"
    verify_text = read_text(verification)
    has_fail = bool(re.search(r"\[FAIL\]", verify_text))
    has_pass = "[PASS]" in verify_text
    if board.passed("M7") and nonempty(verification, 80) and has_pass and not has_fail:
        if phase_at_least(phase, "09-HANDOFF"):
            board.add("M8", "PASS", "VERIFICATION.md memuat bukti [PASS] tanpa baris [FAIL].")
        else:
            board.add("M8", "WAIT", "Bukti runtime ada. Naikkan Current Phase ke 09-HANDOFF.")
    elif not board.passed("M7"):
        board.add("M8", "LOCK", "Selesaikan M7 terlebih dahulu.")
    elif has_fail:
        board.add("M8", "FAIL", "VERIFICATION.md masih memuat [FAIL].")
    else:
        board.add("M8", "FAIL", "docs/VERIFICATION.md belum memuat hasil [PASS].")

    handoff = docs / "HANDOFF.md"
    if (
        board.passed("M8")
        and nonempty(handoff, 200)
        and phase == "COMPLETED"
    ):
        board.add("M9", "PASS", "HANDOFF.md siap dan STATE.md berstatus COMPLETED.")
    elif not board.passed("M8"):
        board.add("M9", "LOCK", "Selesaikan M8 terlebih dahulu.")
    elif nonempty(handoff, 200):
        board.add("M9", "WAIT", "HANDOFF.md ada. Ubah Current Phase menjadi COMPLETED.")
    else:
        board.add("M9", "FAIL", "docs/HANDOFF.md belum ada.")

    return board


def render(board: Board) -> str:
    lines = ["Senior FDE — papan milestone", ""]
    if board.phase is None:
        lines.append("Current Phase: (belum terbaca dari docs/STATE.md)")
    else:
        lines.append(f"Current Phase: {board.phase}")
    lines.append("")
    for code, status, detail in board.rows:
        lines.append(f"[{status}] {code}  {detail}")
    lines.append("")
    if board.passed("M9"):
        lines.append("OUTCOME: pipeline FDE selesai. Spec, UML, rencana, MVP, bukti runtime, dan handoff ada di repo.")
    elif board.passed("M6"):
        lines.append("OUTCOME SEKARANG: spec gate lulus. Langkah berikut adalah membangun dan menyalakan mvp/.")
    else:
        nxt = next((code for code, status, _ in board.rows if status in {"FAIL", "WAIT"}), "M9")
        lines.append(f"POSISI ANDA: kerjakan {nxt} sebelum membuka fase berikutnya.")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Cek milestone workshop Senior FDE.")
    parser.add_argument(
        "--expect",
        default=None,
        help="Kode milestone yang harus [PASS], misalnya M3. Tanpa flag ini, seluruh papan harus [PASS].",
    )
    parser.add_argument("--docs-dir", default="docs", help="Folder artefak. Default: docs")
    args = parser.parse_args()

    docs = Path(args.docs_dir)
    if not docs.is_absolute():
        docs = ROOT / docs
    board = evaluate(docs)
    print(render(board))

    if args.expect:
        code = args.expect.upper()
        if board.status_of(code) == "PASS":
            print(f"\n[PASS] Gate {code} terpenuhi. Boleh lanjut.")
            return 0
        print(f"\n[FAIL] Gate {code} belum [PASS]. Tetap di fase ini.")
        return 1

    if all(status == "PASS" for _code, status, _detail in board.rows):
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
