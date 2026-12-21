#!/usr/bin/env python3
"""In-process OLA verification harness for CRM Thread Triage MVP.

Boots the FastAPI app via TestClient (no external port), triggers the full
sample re-run via GET /api/v1/verification, and writes VERIFICATION.md.

Usage:
    cd examples/crm-thread-triage
    python scripts/verify_ola.py
"""
from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

# Use a separate verification DB so a running dev server is not disturbed.
verify_db = HERE / "mvp" / "_verify.db"
os.environ["CRM_FDE_DB"] = str(verify_db)
if verify_db.exists():
    try:
        verify_db.unlink()
    except PermissionError:
        pass

from fastapi.testclient import TestClient  # noqa: E402

from mvp.main import app, _render_markdown  # noqa: E402


def main() -> int:
    with TestClient(app) as client:
        r = client.get("/api/v1/verification")
        if r.status_code != 200:
            print(f"[FAIL] verification endpoint returned {r.status_code}")
            return 1
        result = r.json()

        # Also exercise the write endpoint so the file path that ships in
        # production is proven alive.
        w = client.post("/api/v1/verification/write")
        if w.status_code != 200:
            print(f"[FAIL] verification/write returned {w.status_code}")
            return 1

    report = _render_markdown(result)
    out = HERE / "VERIFICATION.md"
    out.write_text(report, encoding="utf-8")

    for key in ("ola_1", "ola_2", "ola_3", "ola_4", "ola_5"):
        row = result[key]
        status = "PASS" if row["pass"] else "FAIL"
        print(f"  [{status}] {key}: {row}")
    print(f"Wrote {out}")
    return 0 if result["overall_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
