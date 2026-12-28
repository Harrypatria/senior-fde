#!/usr/bin/env python3
"""OUTPUT_CONTRACT entry point. Standard library only.

Reads only --data. Writes --out/results.csv, actions_results.csv, audit.jsonl.
"""
from __future__ import annotations
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))  # so `from mvp...` works when invoked bare

from mvp.rules import Engine, _rows
from mvp.action_gate import evaluate


def _write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    eng = Engine(args.data)
    outcomes = eng.all_outcomes()
    _write_csv(args.out / "results.csv", outcomes,
               ["request_id", "outcome", "policy_id", "policy_version",
                "missing_items", "evidence_refs"])

    outcomes_by_req = {o["request_id"]: o for o in outcomes}
    action_results = evaluate(_rows(args.data / "actions.csv"), eng.users, outcomes_by_req)
    _write_csv(args.out / "actions_results.csv", action_results,
               ["action_id", "allowed", "reason"])

    now = datetime.now(timezone.utc).isoformat()
    audit_path = args.out / "audit.jsonl"
    with open(audit_path, "w", encoding="utf-8") as fh:
        for o in outcomes:
            fh.write(json.dumps({
                "timestamp": now,
                "request_id": o["request_id"],
                "actor": "system",
                "action": "assess",
                "detail": {"outcome": o["outcome"],
                           "policy_id": o["policy_id"],
                           "policy_version": o["policy_version"]},
            }) + "\n")
        acts = sorted(_rows(args.data / "actions.csv"), key=lambda a: a["attempted_at"])
        ar_by_id = {r["action_id"]: r for r in action_results}
        for a in acts:
            r = ar_by_id.get(a["action_id"], {"allowed": "no", "reason": ""})
            fh.write(json.dumps({
                "timestamp": a["attempted_at"],
                "request_id": a["request_id"],
                "actor": a["user_id"],
                "action": a["action"],
                "action_id": a["action_id"],
                "detail": {"allowed": r["allowed"], "reason": r["reason"]},
            }) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
