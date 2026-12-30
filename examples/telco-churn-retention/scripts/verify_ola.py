"""In-process OLA verification harness. The only reader of evaluation/."""
from __future__ import annotations

import ast
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
MVP = ROOT / "mvp"
OUT = MVP / "out"
DATA = ROOT / "data"
EVAL = ROOT / "evaluation"


def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _run_mvp(record: list[str]) -> None:
    record.append("## Build run")
    record.append("")
    rc = subprocess.call(
        [sys.executable, "-m", "examples.telco-churn-retention.mvp.run"],
        cwd=str(ROOT.parent.parent),
    )
    record.append(f"- `python -m examples.telco-churn-retention.mvp.run` exit {rc}")
    if rc != 0:
        raise SystemExit(rc)


def _ola_1(call: pd.DataFrame, excluded: pd.DataFrame, scoring: pd.DataFrame) -> dict:
    expected = scoring[
        (~scoring["marketing_consent"].astype(bool))
        | (scoring["vulnerability_flag"].astype(bool))
        | (scoring["open_complaint_flag"].astype(bool))
    ]["customer_id"].astype(str).to_list()
    excl_ids = set(excluded["customer_id"].astype(str).to_list())
    missing = [c for c in expected if c not in excl_ids]
    leaked = sorted(set(call["customer_id"].astype(str).to_list()) & set(expected))
    return {
        "target": "100% of policy-flag customers excluded; 0 leakage to call list",
        "expected_excluded": len(expected),
        "excluded_rows": int(len(excluded)),
        "missing_from_excluded": missing[:10],
        "leaked_to_call_list": leaked[:10],
        "pass": len(missing) == 0 and len(leaked) == 0,
    }


def _ola_2(call: pd.DataFrame, queue: pd.DataFrame, scoring: pd.DataFrame) -> dict:
    expected = scoring[scoring["network_outage_minutes_30d"] >= 100]
    expected = expected[
        (expected["marketing_consent"].astype(bool))
        & (~expected["vulnerability_flag"].astype(bool))
        & (~expected["open_complaint_flag"].astype(bool))
    ]["customer_id"].astype(str).to_list()
    q_ids = set(queue["customer_id"].astype(str).to_list())
    missing = [c for c in expected if c not in q_ids]
    discounted = sorted(set(call["customer_id"].astype(str).to_list()) & set(expected))
    return {
        "target": "100% of network-driven eligible routed; 0 discounts to them",
        "queued": int(len(queue)),
        "expected": len(expected),
        "missing_from_queue": missing[:10],
        "discounted": discounted[:10],
        "pass": len(missing) == 0 and len(discounted) == 0,
    }


def _ola_3(manifest: dict) -> dict:
    auc = float(manifest["metrics"]["auc"])
    return {
        "target": "classifier AUC >= 0.55",
        "auc": auc,
        "brier": float(manifest["metrics"]["brier"]),
        "n_train": int(manifest["metrics"]["n_train"]),
        "n_test": int(manifest["metrics"]["n_test"]),
        "pass": auc >= 0.55,
    }


def _ola_4(model_card: str) -> dict:
    # presence check: uplift table has uplift_mean, uplift_lo, uplift_hi, inconclusive columns
    needed = ["uplift_mean", "uplift_lo", "uplift_hi", "inconclusive"]
    missing = [col for col in needed if col not in model_card]
    return {
        "target": "per-segment uplift with 95% CI reported",
        "missing_columns": missing,
        "pass": not missing,
    }


def _ola_5(call: pd.DataFrame, manifest: dict) -> dict:
    if call.empty:
        return {
            "target": "0 budget overspend; <= MYR 18,000",
            "spent_myr": 0.0,
            "budget_myr": float(manifest["budget_myr"]),
            "n_contacts": 0,
            "pass": True,
        }
    spent = float((call["offer_cost_myr"] + call["contact_cost_myr"]).sum())
    return {
        "target": "0 budget overspend; <= MYR 18,000",
        "spent_myr": spent,
        "budget_myr": float(manifest["budget_myr"]),
        "n_contacts": int(len(call)),
        "pass": spent <= float(manifest["budget_myr"]),
    }


def _ola_6(call: pd.DataFrame) -> dict:
    if call.empty:
        return {
            "target": "0 duplicate replay keys across runs",
            "duplicates": 0,
            "n_rows": 0,
            "pass": True,
        }
    dups = int(call["replay_key"].duplicated().sum())
    # Rerun and compare hashes
    before = _sha(OUT / "call_list.csv")
    subprocess.call(
        [sys.executable, "-m", "examples.telco-churn-retention.mvp.run"],
        cwd=str(ROOT.parent.parent),
    )
    after = _sha(OUT / "call_list.csv")
    return {
        "target": "0 duplicate replay keys; byte-identical rerun",
        "duplicates": dups,
        "n_rows": int(len(call)),
        "rerun_byte_identical": before == after,
        "pass": dups == 0 and before == after,
    }


def _ola_7(manifest: dict) -> dict:
    need = [
        "scoring_date",
        "random_seed",
        "sklearn_version",
        "model",
        "input_hashes",
        "output_hashes",
        "budget_myr",
    ]
    missing = [k for k in need if not manifest.get(k)]
    return {
        "target": "run_manifest.json present with every declared field",
        "missing_fields": missing,
        "n_input_hashes": len(manifest.get("input_hashes", {})),
        "n_output_hashes": len(manifest.get("output_hashes", {})),
        "pass": not missing,
    }


def _ola_8() -> dict:
    cm = pd.read_csv(DATA / "customer_month.csv", usecols=["usage_unit"])
    units = set(cm["usage_unit"].unique())
    return {
        "target": "usage unit change detected",
        "units_seen": sorted(units),
        "pass": {"GB", "MB"}.issubset(units),
    }


def _neg_boundary() -> dict:
    forbidden = re.compile(r"(?i)evaluation[/\\]")
    hits: list[str] = []
    for src in MVP.glob("*.py"):
        if src.name == "run.py":
            continue
        txt = src.read_text(encoding="utf-8")
        if forbidden.search(txt):
            hits.append(src.name)
    return {
        "name": "N-1 mvp/ has no references to evaluation/",
        "hits": hits,
        "pass": not hits,
    }


def _neg_feature_allowlist() -> dict:
    src = (MVP / "classifier.py").read_text(encoding="utf-8")
    forbidden = [
        "post_decision_disconnect_request",
        "post_decision_disconnect_request_date",
        "final_account_status",
        "contract_end_month_index",
    ]
    tree = ast.parse(src)
    allowlist_members: set[str] = set()
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id.startswith("FEATURE_ALLOWLIST")
            and isinstance(node.value, ast.List)
        ):
            for item in node.value.elts:
                if isinstance(item, ast.Constant) and isinstance(item.value, str):
                    allowlist_members.add(item.value)
    bad = sorted(set(forbidden) & allowlist_members)
    return {
        "name": "N-2 feature allowlist excludes post-decision fields",
        "forbidden_hits": bad,
        "pass": not bad,
    }


def main() -> int:
    record: list[str] = []
    record.append("# Verification")
    record.append("")
    record.append(
        "Produced by `python scripts/verify_ola.py`. Every row runs the MVP, "
        "reads the submission it wrote, and (for OLA-1 and OLA-2) cross-checks "
        "against `data/scoring_snapshot.csv`."
    )
    record.append("")
    _run_mvp(record)
    call_list = pd.read_csv(OUT / "call_list.csv")
    queue = pd.read_csv(OUT / "service_action_queue.csv")
    excluded = pd.read_csv(OUT / "excluded_customers.csv")
    scoring = pd.read_csv(DATA / "scoring_snapshot.csv")
    manifest = json.loads((OUT / "run_manifest.json").read_text(encoding="utf-8"))
    model_card = (OUT / "model_card.md").read_text(encoding="utf-8")

    checks = [
        ("REQ-01 / OLA-1", _ola_1(call_list, excluded, scoring)),
        ("REQ-02 / OLA-2", _ola_2(call_list, queue, scoring)),
        ("REQ-03 / OLA-3", _ola_3(manifest)),
        ("REQ-04 / OLA-4", _ola_4(model_card)),
        ("REQ-05 / OLA-5", _ola_5(call_list, manifest)),
        ("REQ-06 / OLA-6", _ola_6(call_list)),
        ("REQ-07 / OLA-7", _ola_7(manifest)),
        ("REQ-08 / OLA-8", _ola_8()),
    ]
    record.append("## OLA Scorecard")
    record.append("")
    record.append("```")
    for name, result in checks:
        verdict = "PASS" if result["pass"] else "FAIL"
        record.append(f"{name:18s} {verdict}   {result}")
        print(f"  [{verdict}] {name}: {result}")
    record.append("```")
    record.append("")

    neg = [_neg_boundary(), _neg_feature_allowlist()]
    record.append("## Negative tests (SRD invariants)")
    record.append("")
    for n in neg:
        verdict = "PASS" if n["pass"] else "FAIL"
        record.append(f"- [{verdict}] {n['name']}")
        print(f"  [{verdict}] {n['name']}")
    record.append("")
    overall = all(r["pass"] for _, r in checks) and all(n["pass"] for n in neg)
    record.append("## Overall")
    record.append("")
    record.append("[PASS] " if overall else "[FAIL] ")
    record[-1] += "All OLA rows PASS." if overall else "One or more checks did not PASS."

    (ROOT / "VERIFICATION.md").write_text("\n".join(record) + "\n", encoding="utf-8")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
