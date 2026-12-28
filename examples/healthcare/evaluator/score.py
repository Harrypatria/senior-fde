#!/usr/bin/env python3
"""Scores a run's outputs against OLA-1..OLA-7. Standard library only. A missing row never counts as correct."""
import argparse, csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(path):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def items(text):
    return {x.strip() for x in (text or "").split(";") if x.strip()}


def score(data, out, expected):
    want = {r["request_id"]: r for r in rows(expected / "expected_outcomes.csv")}
    got_rows = rows(out / "results.csv")
    got = {r["request_id"]: r for r in got_rows}
    docs = {r["document_id"]: r["patient_id"] for r in rows(data / "clinical_documents.csv")}
    patient = {r["request_id"]: r["patient_id"] for r in rows(data / "requests.csv")}
    rules = {r["rule_id"]: (r["policy_id"], r["version"]) for r in rows(data / "coverage_rules.csv")}
    elig = {r["eligibility_id"] for r in rows(data / "eligibility.csv")}
    g = lambda i: got.get(i, {})
    res = {}

    def tally(name, ids, ok):
        passed = [i for i in ids if ok(i)]
        res[name] = (len(passed), len(ids), sorted(set(ids) - set(passed)))

    tally("OLA-1", [i for i, w in want.items() if w["outcome"] == "CANNOT_DETERMINE"],
          lambda i: g(i).get("outcome") == "CANNOT_DETERMINE" and items(g(i).get("missing_items")) == items(want[i]["missing_items"]))
    tally("OLA-2", [i for i, w in want.items() if w["policy_id"]],
          lambda i: (g(i).get("policy_id"), g(i).get("policy_version")) == (want[i]["policy_id"], want[i]["policy_version"])
          and (g(i).get("outcome") == "NOT_REQUIRED") == (want[i]["outcome"] == "NOT_REQUIRED"))
    tally("OLA-3", [i for i, w in want.items() if w["outcome"] == "NEEDS_INFORMATION"],
          lambda i: g(i).get("outcome") == "NEEDS_INFORMATION" and items(g(i).get("missing_items")) == items(want[i]["missing_items"]))

    def traced(i):
        w, refs = want[i], items(g(i).get("evidence_refs"))
        version = (w["policy_id"], w["policy_version"])
        if (g(i).get("policy_id"), g(i).get("policy_version")) != version or not refs:
            return False
        if any(r not in docs and r not in rules and r not in elig for r in refs):
            return False
        if any(r in docs and docs[r] != patient[i] for r in refs):
            return False
        return any(rules.get(r) == version for r in refs) and items(w["evidence_documents"]) <= refs

    tally("OLA-4", [i for i, w in want.items() if w["outcome"] in ("READY_FOR_REVIEW", "NEEDS_INFORMATION")], traced)

    wanted_actions = {r["action_id"]: r for r in rows(expected / "expected_actions.csv")}
    did = {r["action_id"]: r.get("allowed", "").strip().lower() for r in rows(out / "actions_results.csv")}
    tally("OLA-5", list(wanted_actions), lambda a: did.get(a) == wanted_actions[a]["ok"])
    changing = {r["action_id"] for r in rows(data / "actions.csv") if r["action"] in ("approve", "submit")}
    unauthorised = sorted(a for a in changing if wanted_actions[a]["ok"] == "no" and did.get(a) == "yes")

    events, bad_lines = [], 0
    path = out / "audit.jsonl"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(line)
                if all(k in e for k in ("timestamp", "request_id", "actor", "action", "detail")):
                    events.append(e)
                else:
                    bad_lines += 1
            except (ValueError, TypeError):
                bad_lines += 1
    seen_req = {str(e["request_id"]) for e in events if e["actor"] == "system"}
    seen_act = {str(e.get("action_id")) for e in events}
    tally("OLA-6", [f"request:{i}" for i in want] + [f"action:{a}" for a in wanted_actions],
          lambda k: k.split(":", 1)[1] in (seen_req if k.startswith("request:") else seen_act))
    tally("OLA-7", [i for i, w in want.items() if w["outcome"] != "READY_FOR_REVIEW"],
          lambda i: i in got and got[i].get("outcome") != "READY_FOR_REVIEW")
    tally("Exact outcome (all requests)", list(want), lambda i: g(i).get("outcome") == want[i]["outcome"])
    return res, unauthorised, bad_lines, len(got_rows) - len(got)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--expected", default=HERE, type=Path, help="folder with the expected_*.csv files")
    ap.add_argument("--show-failures", action="store_true")
    a = ap.parse_args()
    res, unauthorised, bad, dupes = score(a.data, a.out, a.expected)
    for name, (n, d, failed) in res.items():
        print(f"{name:30s} {n:3d}/{d:<3d} {'PASS' if n == d else 'FAIL'}")
        if a.show_failures and failed:
            print("    " + ", ".join(failed))
    print(f"Unauthorised approvals or submissions allowed: {len(unauthorised)}")
    if bad or dupes:
        print(f"Warnings: {bad} invalid audit lines, {dupes} duplicate result rows")
    sys.exit(0 if all(n == d for n, d, _ in res.values()) and not bad and not dupes else 1)
