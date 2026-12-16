#!/usr/bin/env python3
"""End-to-end live-server verification for Heavy Fleet PdM MVP.

Starts uvicorn on :8000, runs the smoke_test, executes four runtime perturbations
(REQ-01..REQ-04 / SYS-01..SYS-04), writes real HTTP evidence to
`examples/heavy-fleet-ttf/VERIFICATION.md`, then shuts the server down.
"""
from __future__ import annotations

import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
EX_ROOT = HERE.parent
REPO_ROOT = EX_ROOT.parent.parent
BASE = "http://127.0.0.1:8000"
REPORT = EX_ROOT / "VERIFICATION.md"
SMOKE = REPO_ROOT / "skills" / "senior-fde-verify" / "scripts" / "smoke_test.py"


def http_json(method, url, body=None, timeout=5.0):
    data = None
    headers = {}
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="ignore")
            status = resp.status
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="ignore")
        status = exc.code
    dt_ms = round((time.time() - t0) * 1000, 1)
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        payload = raw
    return status, payload, dt_ms


def wait_ready(url, deadline_s=20.0):
    end = time.time() + deadline_s
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=1.0) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.4)
    return False


def port_free(port):
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


def main() -> int:
    if not port_free(8000):
        print("[FAIL] Port 8000 already in use; free it before running.", file=sys.stderr)
        return 2

    env = {**os.environ, "PYTHONPATH": str(EX_ROOT), "SENIOR_FDE_DB": str(HERE / "_sim.db")}
    # Reset DB
    db_file = HERE / "_sim.db"
    if db_file.exists():
        db_file.unlink()

    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "mvp.main:app",
         "--host", "127.0.0.1", "--port", "8000", "--log-level", "warning"],
        cwd=str(EX_ROOT), env=env,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    try:
        if not wait_ready(f"{BASE}/health"):
            print("[FAIL] Server did not become ready.", file=sys.stderr)
            return 3

        # Smoke test
        smoke = subprocess.run([sys.executable, str(SMOKE)], capture_output=True, text=True)
        smoke_ok = smoke.returncode == 0
        smoke_log = (smoke.stdout + smoke.stderr).strip()

        evidence: list[dict] = []
        verdicts: list[tuple[str, str, str, bool]] = []  # (req, sys, scenario, ok)

        # --- Test 1: REQ-01 / SYS-01 ---
        st, body, ms = http_json("GET", f"{BASE}/api/v1/survival-curves")
        std = body.get("STANDARD_DUTY", {}) if isinstance(body, dict) else {}
        sev = body.get("SEVERE_DUTY", {}) if isinstance(body, dict) else {}
        std_med = float(std.get("median_ttf") or 0)
        sev_med = float(sev.get("median_ttf") or 0)
        std_cens = int(std.get("censored_runs") or 0)
        sev_cens = int(sev.get("censored_runs") or 0)
        t1_ok = (st == 200 and 0 < sev_med < std_med and std_cens > 0 and sev_cens > 0)
        evidence.append({
            "title": "Test 1 — REQ-01 / SYS-01: Kaplan-Meier right-censored T50 ordering",
            "req": "REQ-01", "sys": "SYS-01",
            "calls": [{
                "ts": datetime.utcnow().isoformat() + "Z",
                "method": "GET", "url": "/api/v1/survival-curves",
                "status": st, "ms": ms,
                "summary": {
                    "STANDARD_DUTY": {"median_ttf": std_med, "total_runs": std.get("total_runs"),
                                       "censored_runs": std_cens, "points": len(std.get("times", []))},
                    "SEVERE_DUTY": {"median_ttf": sev_med, "total_runs": sev.get("total_runs"),
                                     "censored_runs": sev_cens, "points": len(sev.get("times", []))},
                },
            }],
            "assertion": f"SEVERE_DUTY T50 ({sev_med}) < STANDARD_DUTY T50 ({std_med}) and both regimes have censored runs ({std_cens}, {sev_cens}).",
            "ok": t1_ok,
        })
        verdicts.append(("REQ-01", "SYS-01", "Kaplan-Meier T50 ordering + censoring", t1_ok))

        # --- Test 2: REQ-02 / SYS-02 ---
        calls_t2 = []
        idle = {"asset_id": "MIN-HT-01", "engine_hours": 3800,
                "vibration_rms_mms": 1.0, "oil_temp_c": 60.0, "load_factor_pct": 10}
        st_i, body_i, ms_i = http_json("POST", f"{BASE}/api/v1/telemetry", idle)
        calls_t2.append({"ts": datetime.utcnow().isoformat() + "Z", "method": "POST",
                         "url": "/api/v1/telemetry", "body": idle,
                         "status": st_i, "ms": ms_i, "response": body_i})
        idle_ok = (st_i == 202 and isinstance(body_i, dict) and body_i.get("decision") == "IGNORED_IDLE")

        spike = {"asset_id": "MIN-HT-01", "engine_hours": 4100,
                 "vibration_rms_mms": 5.2, "oil_temp_c": 85.0, "load_factor_pct": 90}
        st_s, body_s, ms_s = http_json("POST", f"{BASE}/api/v1/telemetry", spike)
        calls_t2.append({"ts": datetime.utcnow().isoformat() + "Z", "method": "POST",
                         "url": "/api/v1/telemetry", "body": spike,
                         "status": st_s, "ms": ms_s, "response": body_s})
        shift_ok = (
            st_s == 202 and isinstance(body_s, dict)
            and body_s.get("regime") == "SEVERE_DUTY"
            and float(body_s.get("rul_hours", 1e9)) < 240.0
        )
        t2_ok = idle_ok and shift_ok
        evidence.append({
            "title": "Test 2 — REQ-02 / SYS-02: Idle filter + severe-duty regime shift & lead-time breach",
            "req": "REQ-02", "sys": "SYS-02",
            "calls": calls_t2,
            "assertion": "Idle packet returns IGNORED_IDLE; high-vibration packet shifts regime to SEVERE_DUTY with rul_hours < 240.",
            "ok": t2_ok,
        })
        verdicts.append(("REQ-02", "SYS-02", "Idle filter + severe-duty shift + RUL<240", t2_ok))

        # --- Test 3: REQ-03 / SYS-03 ---
        calls_t3 = []
        counts = {"WORK_ORDER_QUEUED": 0, "SUPPRESSED_DUPLICATE": 0, "OTHER": 0}
        payload_3 = {"asset_id": "OG-PMP-03", "engine_hours": 4550,
                     "vibration_rms_mms": 5.5, "oil_temp_c": 85.0, "load_factor_pct": 90}
        burst_start = time.time()
        for i in range(8):
            st_r, body_r, ms_r = http_json("POST", f"{BASE}/api/v1/telemetry", payload_3)
            d = body_r.get("decision") if isinstance(body_r, dict) else "OTHER"
            counts[d if d in counts else "OTHER"] = counts.get(d if d in counts else "OTHER", 0) + 1
            calls_t3.append({"ts": datetime.utcnow().isoformat() + "Z", "method": "POST",
                             "url": "/api/v1/telemetry", "body": payload_3,
                             "status": st_r, "ms": ms_r, "response": body_r,
                             "decision": d, "i": i})
        burst_s = round(time.time() - burst_start, 3)
        t3_ok = (counts["WORK_ORDER_QUEUED"] == 1 and counts["SUPPRESSED_DUPLICATE"] == 7)
        evidence.append({
            "title": "Test 3 — REQ-03 / SYS-03: Idempotent duplicate suppression under replay burst",
            "req": "REQ-03", "sys": "SYS-03",
            "calls": calls_t3,
            "assertion": f"8 identical critical packets in {burst_s}s → exactly 1 WORK_ORDER_QUEUED and 7 SUPPRESSED_DUPLICATE (observed: {counts}).",
            "ok": t3_ok,
        })
        verdicts.append(("REQ-03", "SYS-03", "Replay burst idempotent suppression", t3_ok))

        # --- Test 4: REQ-04 / SYS-04 ---
        # Exhaust 15-token bucket so mock ERP returns 429, then force 3 dispatch-once
        # attempts on the queued WO from Test 3; MAX_ATTEMPTS=3 → CIRCUIT_OPEN.
        calls_t4 = []
        drain = []
        for i in range(25):
            st_d, body_d, ms_d = http_json(
                "POST", f"{BASE}/mock-erp/work-orders",
                {"asset_id": "DRAIN", "priority": "P1", "idempotency_key": f"d-{i}"},
            )
            drain.append(st_d)
        burst_429 = drain.count(429)
        calls_t4.append({"ts": datetime.utcnow().isoformat() + "Z",
                         "note": "Bucket drain: 25 rapid POST /mock-erp/work-orders",
                         "status_codes": drain, "http_429_count": burst_429})

        # Trip the circuit: repeatedly call dispatch-once while bucket stays near-empty
        # until the endpoint reports CIRCUIT_OPEN (attempts == MAX_ATTEMPTS == 3), with
        # a hard loop cap to prove no infinite looping.
        attempts_seen = []
        rate_limited_seen = 0
        circuit_open_seen = False
        LOOP_CAP = 6
        for i in range(LOOP_CAP):
            st_x, body_x, ms_x = http_json("POST", f"{BASE}/api/v1/dispatch-once")
            calls_t4.append({"ts": datetime.utcnow().isoformat() + "Z",
                             "method": "POST", "url": "/api/v1/dispatch-once",
                             "status": st_x, "ms": ms_x, "response": body_x, "i": i})
            if isinstance(body_x, dict):
                if "attempts" in body_x:
                    attempts_seen.append(body_x.get("attempts"))
                if body_x.get("status") == "RATE_LIMITED":
                    rate_limited_seen += 1
                if body_x.get("status") == "CIRCUIT_OPEN":
                    circuit_open_seen = True
                    break

        # Confirm persisted state: queued WO row should now be CIRCUIT_OPEN with attempts=3
        st_a, audit, _ = http_json("GET", f"{BASE}/api/v1/audit?limit=50")
        audit_rows = audit if isinstance(audit, list) else []
        calls_t4.append({"ts": datetime.utcnow().isoformat() + "Z",
                         "method": "GET", "url": "/api/v1/audit?limit=50",
                         "status": st_a, "rows_returned": len(audit_rows)})
        t4_ok = (
            burst_429 >= 1
            and rate_limited_seen >= 1
            and circuit_open_seen
            and max(attempts_seen or [0]) >= 3
            and i < LOOP_CAP - 1  # tripped before the safety cap
        )
        evidence.append({
            "title": "Test 4 — REQ-04 / SYS-04: ERP 429 back-off + circuit breaker at attempts==3",
            "req": "REQ-04", "sys": "SYS-04",
            "calls": calls_t4,
            "assertion": (
                f"Mock ERP returned HTTP 429 {burst_429}× under burst; "
                f"dispatch-once observed RATE_LIMITED {rate_limited_seen}× with attempts "
                f"climbing to {max(attempts_seen or [0])}; endpoint returned CIRCUIT_OPEN "
                f"after {i+1} iterations (cap={LOOP_CAP}, no infinite loop)."
            ),
            "ok": t4_ok,
        })
        verdicts.append(("REQ-04", "SYS-04", "ERP 429 back-off + circuit breaker", t4_ok))

        # --- Write VERIFICATION.md ---
        now = datetime.utcnow().isoformat() + "Z"
        lines = [
            "# MVP Verification & Eval Report — Multi-Sector Heavy Equipment PdM",
            "",
            f"- **Generated**: {now}",
            f"- **Base URL**: {BASE}",
            f"- **Smoke test**: {'PASS' if smoke_ok else 'FAIL'} (`skills/senior-fde-verify/scripts/smoke_test.py`)",
            "",
            "```",
            smoke_log,
            "```",
            "",
            "## Acceptance Matrix",
            "",
            "| BRD ID | System ID | Scenario | Status |",
            "|--------|-----------|----------|--------|",
        ]
        for req, syss, scenario, ok in verdicts:
            lines.append(f"| {req} | {syss} | {scenario} | {'PASS' if ok else 'FAIL'} |")
        lines.append("")

        for e in evidence:
            lines += [
                f"## {e['title']}",
                "",
                f"- **Status**: {'PASS' if e['ok'] else 'FAIL'}",
                f"- **Assertion**: {e['assertion']}",
                "",
                "### Runtime HTTP evidence",
                "",
                "```json",
                json.dumps(e["calls"], indent=2, default=str),
                "```",
                "",
            ]

        overall_ok = smoke_ok and all(v[3] for v in verdicts)
        lines += ["---", "", f"**Overall**: {'PASS' if overall_ok else 'FAIL'}", ""]
        REPORT.write_text("\n".join(lines), encoding="utf-8")

        # Console summary
        for req, syss, scen, ok in verdicts:
            print(f"  [{'PASS' if ok else 'FAIL'}] {req}/{syss} {scen}")
        print(f"Smoke: {'PASS' if smoke_ok else 'FAIL'}; Overall: {'PASS' if overall_ok else 'FAIL'}")
        print(f"Wrote {REPORT}")
        return 0 if overall_ok else 1
    finally:
        try:
            if os.name == "nt":
                proc.terminate()
            else:
                proc.send_signal(signal.SIGTERM)
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    sys.exit(main())
