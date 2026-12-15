#!/usr/bin/env python3
"""Multi-step simulation & eval harness for Heavy Fleet PdM MVP.

Usage (server must be running on :8000):
    python3 simulate_eval.py
    python3 simulate_eval.py --base-url http://127.0.0.1:8000 --write-report ../VERIFICATION.md
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path


def http_json(method: str, url: str, body: dict | None = None) -> tuple[int, dict | list | str]:
    data = None
    headers = {}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            raw = resp.read().decode("utf-8")
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                return resp.status, raw
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="ignore")
        try:
            return exc.code, json.loads(raw)
        except json.JSONDecodeError:
            return exc.code, raw


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--write-report", default=None)
    args = parser.parse_args()
    base = args.base_url.rstrip("/")

    rows: list[dict] = []
    failures = 0

    # 1) Survival curves / KM accuracy
    status, curves = http_json("GET", f"{base}/api/v1/survival-curves")
    ok = status == 200 and isinstance(curves, dict)
    severe_med = float(curves.get("SEVERE_DUTY", {}).get("median_ttf", 0)) if ok else 0
    std_med = float(curves.get("STANDARD_DUTY", {}).get("median_ttf", 0)) if ok else 0
    km_ok = ok and severe_med > 0 and std_med > 0 and severe_med < std_med
    rows.append(
        {
            "req": "REQ-01",
            "sys": "SYS-01",
            "scenario": "Kaplan-Meier right-censored accuracy",
            "input": "GET /api/v1/survival-curves",
            "observed": f"SEVERE_DUTY median={severe_med} STANDARD_DUTY median={std_med}",
            "status": "PASS" if km_ok else "FAIL",
        }
    )
    if not km_ok:
        failures += 1

    # 2) Regime shift + RUL < 240
    payload = {
        "asset_id": "MIN-HT-01",
        "engine_hours": 4120,
        "vibration_rms_mms": 5.1,
        "oil_temp_c": 84.5,
        "load_factor_pct": 88,
    }
    status, body = http_json("POST", f"{base}/api/v1/telemetry", payload)
    decision = body.get("decision") if isinstance(body, dict) else None
    rul = float(body.get("rul_hours", 9999)) if isinstance(body, dict) else 9999
    regime = body.get("regime") if isinstance(body, dict) else None
    shift_ok = status == 202 and regime == "SEVERE_DUTY" and rul < 240 and decision in {
        "WORK_ORDER_QUEUED",
        "SUPPRESSED_DUPLICATE",
    }
    rows.append(
        {
            "req": "REQ-02",
            "sys": "SYS-02",
            "scenario": "Mining vibration/temp regime shift",
            "input": json.dumps(payload),
            "observed": f"status={status} decision={decision} regime={regime} rul={rul}",
            "status": "PASS" if shift_ok else "FAIL",
        }
    )
    if not shift_ok:
        failures += 1

    # 3) Replay suppression (8x)
    suppressed = 0
    queued = 0
    for _ in range(8):
        st, b = http_json(
            "POST",
            f"{base}/api/v1/telemetry",
            {
                "asset_id": "OG-PMP-03",
                "engine_hours": 4550,
                "vibration_rms_mms": 5.5,
                "oil_temp_c": 85.0,
                "load_factor_pct": 90,
            },
        )
        d = b.get("decision") if isinstance(b, dict) else None
        if d == "SUPPRESSED_DUPLICATE":
            suppressed += 1
        if d == "WORK_ORDER_QUEUED":
            queued += 1
    replay_ok = queued <= 1 and suppressed >= 7
    rows.append(
        {
            "req": "REQ-03",
            "sys": "SYS-03",
            "scenario": "Satellite/cellular replay duplicate suppression",
            "input": "8 identical critical packets for OG-PMP-03",
            "observed": f"queued={queued} suppressed={suppressed}",
            "status": "PASS" if replay_ok else "FAIL",
        }
    )
    if not replay_ok:
        failures += 1

    # 4) Rate limit probe (burst mock ERP via worker path is async; probe endpoint)
    rate_hits = 0
    for _ in range(20):
        st, _ = http_json(
            "POST",
            f"{base}/mock-erp/work-orders",
            {"asset_id": "TEST", "priority": "P1", "idempotency_key": f"k-{_}"},
        )
        if st == 429:
            rate_hits += 1
    rate_ok = rate_hits >= 1
    rows.append(
        {
            "req": "REQ-04",
            "sys": "SYS-04",
            "scenario": "ERP 429 burst & rate limit",
            "input": "20 rapid POST /mock-erp/work-orders",
            "observed": f"http_429_count={rate_hits}",
            "status": "PASS" if rate_ok else "FAIL",
        }
    )
    if not rate_ok:
        failures += 1

    # Print matrix
    print("Requirement & Eval Acceptance Matrix")
    for r in rows:
        print(f"  [{r['status']}] {r['req']}/{r['sys']} {r['scenario']} -> {r['observed']}")

    report = [
        "# MVP Verification & Eval Report — Multi-Sector Heavy Equipment PdM",
        "",
        f"- **Spec / Simulation**: {'[PASS]' if failures == 0 else '[FAIL]'} "
        f"{failures} failed check(s).",
        "",
        "## Requirement & Eval Acceptance Matrix",
        "",
        "| BRD ID | System ID | Simulation / Eval Scenario | Input / Perturbation | Observed Output | Status |",
        "|--------|-----------|----------------------------|----------------------|-----------------|--------|",
    ]
    for r in rows:
        report.append(
            f"| {r['req']} | {r['sys']} | {r['scenario']} | `{r['input'][:60]}` | {r['observed']} | [{r['status']}] |"
        )
    report.append("")
    text = "\n".join(report)

    if args.write_report:
        Path(args.write_report).write_text(text + "\n", encoding="utf-8")
        print(f"Wrote {args.write_report}")
    else:
        print(text)

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
