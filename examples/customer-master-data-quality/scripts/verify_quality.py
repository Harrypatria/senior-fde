#!/usr/bin/env python3
"""Reproducible OLA harness — boots FastAPI via TestClient, runs linkage + changes,
then persists VERIFICATION.md. Exits 0 iff all eight OLAs PASS."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["CMDQ_RESET"] = "1"
os.environ["CMDQ_DB"] = str(ROOT / "mvp" / "_verify.db")

from fastapi.testclient import TestClient  # noqa: E402

from mvp.main import app  # noqa: E402


def main() -> int:
    with TestClient(app) as client:
        r = client.post("/api/v1/linkage/run")
        assert r.status_code == 200, r.text
        link = r.json()
        r = client.post("/api/v1/changes/run")
        assert r.status_code == 200, r.text
        chg = r.json()
        # exact-replay = second run must create zero new decisions
        r2 = client.post("/api/v1/linkage/run").json()
        r3 = client.post("/api/v1/changes/run").json()
        assert r2["new_decisions"] == 0, r2
        assert r3["new_decisions"] == 0, r3

        r = client.get("/api/v1/verification")
        olas = r.json()
        r = client.post("/api/v1/verification/write")
        write = r.json()

    all_pass = all(v["pass"] for v in olas.values())
    print("link:", link["counts"], "new=", link["new_decisions"])
    print("changes:", chg["counts"], "new=", chg["new_decisions"])
    for k, v in olas.items():
        print(f"  [{'PASS' if v['pass'] else 'FAIL'}] {k}:",
              json.dumps({kk: vv for kk, vv in v.items() if kk != 'report'},
                         default=str)[:220])
    print("Wrote", write["written"])
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
