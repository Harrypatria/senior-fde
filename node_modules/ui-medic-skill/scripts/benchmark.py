"""UI Medic benchmark runner.

Spins up a local http.server over tests/benchmark/fixtures, runs
scripts/url_scan.py against each fixture, compares the resulting
finding ids to tests/benchmark/expected.json, and reports precision
and recall.

Exits 0 if precision == 1.0 and recall == 1.0 across all fixtures,
non-zero otherwise. CI uses that exit code.

Stdlib only.
"""
from __future__ import annotations

import http.server
import json
import pathlib
import socket
import subprocess
import sys
import threading
import time
from typing import Iterable

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIX_DIR = ROOT / "tests" / "benchmark" / "fixtures"
EXPECTED = ROOT / "tests" / "benchmark" / "expected.json"
URL_SCAN = ROOT / "scripts" / "url_scan.py"


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _serve(port: int) -> http.server.ThreadingHTTPServer:
    handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=str(FIX_DIR), **k)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    for _ in range(50):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.1):
                return srv
        except OSError:
            time.sleep(0.05)
    raise RuntimeError("fixture server did not come up")


def _run_scan(url: str) -> list[dict]:
    out = subprocess.run(
        [sys.executable, str(URL_SCAN), url],
        capture_output=True, text=True, timeout=30, check=True,
    )
    data = json.loads(out.stdout)
    return data.get("findings", [])


def _score(expected: Iterable[str], actual: Iterable[str]) -> tuple[int, int, int]:
    exp = set(expected)
    act = set(actual)
    return len(exp & act), len(act - exp), len(exp - act)


def main() -> int:
    spec = json.loads(EXPECTED.read_text(encoding="utf-8"))
    port = _free_port()
    srv = _serve(port)
    try:
        total_tp = total_fp = total_fn = 0
        rows = []
        for name, meta in spec["fixtures"].items():
            url = f"http://127.0.0.1:{port}/{name}"
            findings = _run_scan(url)
            ids = [f["id"] for f in findings]
            tp, fp, fn = _score(meta["ids"], ids)
            total_tp += tp; total_fp += fp; total_fn += fn
            rows.append((name, tp, fp, fn, sorted(set(ids) - set(meta["ids"])), sorted(set(meta["ids"]) - set(ids))))
    finally:
        srv.shutdown()

    precision = total_tp / (total_tp + total_fp) if (total_tp + total_fp) else 1.0
    recall    = total_tp / (total_tp + total_fn) if (total_tp + total_fn) else 1.0

    print(json.dumps({
        "fixtures": [
            {
                "name": r[0],
                "true_positive": r[1],
                "false_positive": r[2],
                "false_negative": r[3],
                "unexpected": r[4],
                "missed":     r[5],
            } for r in rows
        ],
        "precision": precision,
        "recall":    recall,
    }, indent=2))

    return 0 if precision == 1.0 and recall == 1.0 else 1


if __name__ == "__main__":
    sys.exit(main())
