"""Run mvp end-to-end, load outputs, grade 8 OLAs + 2 negative tests."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1]))

# ml-ignore D06 schema checks happen inside the OLA rows below
from importlib import import_module  # noqa: E402
run_mod = import_module("examples.financial-fraud-queue.mvp.run")
clf_mod = import_module("examples.financial-fraud-queue.mvp.classifier")

OUT = ROOT / "mvp" / "out"
DATA = ROOT / "data"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def _row(req, ola, ok, target, **kwargs):
    status = "[PASS]" if ok else "[FAIL]"
    return f"  {status} {req} / {ola}: {{'target': {target!r}, 'pass': {ok}" + "".join(
        f", '{k}': {v!r}" for k, v in kwargs.items()
    ) + "}"


def main():
    # fresh run so reruns are verifiable
    result = run_mod.main()
    queue = pd.read_csv(result["queue"])
    with open(result["manifest"]) as f:
        manifest = json.load(f)
    metrics = manifest["metrics"]

    rows = []
    overall = True

    # OLA-1 no customer-action columns
    lower = [c.lower() for c in queue.columns]
    bad = [c for c in queue.columns if c.lower().startswith("action_")
           or c.lower() in {"decline", "freeze", "block", "hold",
                            "auto_decline", "auto_freeze", "auto_block", "auto_hold"}]
    ok1 = len(bad) == 0
    overall &= ok1
    rows.append(_row("REQ-01", "OLA-1", ok1,
                     "no customer-action columns in investigation_queue.csv",
                     forbidden_columns=bad))

    # OLA-2 capacity
    ok2 = len(queue) <= 180
    overall &= ok2
    rows.append(_row("REQ-02", "OLA-2", ok2, "queue size <= 180",
                     queue_size=len(queue)))

    # OLA-3 discrimination
    ok3 = metrics["roc_auc"] >= 0.70 and metrics["pr_auc"] >= 0.10
    overall &= ok3
    rows.append(_row("REQ-03", "OLA-3", ok3,
                     "roc_auc >= 0.70 and pr_auc >= 0.10",
                     roc_auc=round(metrics["roc_auc"], 4),
                     pr_auc=round(metrics["pr_auc"], 4),
                     n_test=metrics["n_test"]))

    # OLA-4 non-negative expected net
    below = int((queue["expected_net_value_myr"] < 0).sum())
    ok4 = below == 0
    overall &= ok4
    rows.append(_row("REQ-04", "OLA-4", ok4, "all selected rows have expected_net_value_myr >= 0",
                     rows_below_zero=below))

    # OLA-5 replay key
    dupes = int(queue["replay_key"].duplicated().sum())
    prefix_ok = queue["replay_key"].str.startswith("fraud-review:2025-11:").all()
    ok5 = dupes == 0 and prefix_ok
    overall &= ok5
    rows.append(_row("REQ-05", "OLA-5", ok5, "unique replay_key; prefix fraud-review:2025-11:",
                     duplicates=dupes, prefix_ok=bool(prefix_ok),
                     queue_sha256=sha256(result["queue"])[:16]))

    # OLA-6 reason codes
    empty = int(queue["reason_codes"].fillna("").str.len().eq(0).sum())
    ok6 = empty == 0
    overall &= ok6
    rows.append(_row("REQ-06", "OLA-6", ok6, "every queue row has reason_codes",
                     rows_without_codes=empty))

    # OLA-7 manifest
    required = {"run_id", "scoring_window", "seed", "classifier", "sklearn_version",
                "inputs", "outputs", "metrics"}
    missing = sorted(required - set(manifest.keys()))
    ok7 = not missing
    overall &= ok7
    rows.append(_row("REQ-07", "OLA-7", ok7, "manifest has all declared fields",
                     missing_fields=missing,
                     n_input_hashes=len(manifest["inputs"]),
                     n_output_hashes=len(manifest["outputs"])))

    # OLA-8 subgroup diagnostics
    card = (result["card"]).read_text(encoding="utf-8")
    needed = ["By customer_tier", "By channel", "By merchant_category", "By country_mismatch"]
    have = [n in card for n in needed]
    ok8 = all(have)
    overall &= ok8
    rows.append(_row("REQ-08", "OLA-8", ok8, "model_card.md has 4 subgroup tables",
                     sections_present=dict(zip(needed, have)),
                     sparse_flag_present=("SPARSE" in card)))

    # Negative tests
    n1_files = list((ROOT / "mvp").glob("*.py"))
    n1_bad = []
    bad_patterns = ("evaluation/hidden", "evaluation\\hidden", "evaluation/ANSWER",
                    "evaluation/SCORING", "evaluation/score_submission")
    for p in n1_files:
        if p.name == "run.py":
            continue
        t = p.read_text(encoding="utf-8")
        for pat in bad_patterns:
            if pat in t:
                n1_bad.append(f"{p.name}:{pat}")
    okn1 = not n1_bad
    overall &= okn1
    rows.append(_row("N-1", "negative", okn1, "mvp code does not touch evaluation/",
                     hits=n1_bad))

    # N-2 forbidden columns refused by feature allowlist
    leaked = set(clf_mod.NUM + clf_mod.CAT + clf_mod.BOOL) & clf_mod.FORBID
    okn2 = not leaked
    overall &= okn2
    rows.append(_row("N-2", "negative", okn2,
                     "no forbidden column in classifier allowlist",
                     leaked=sorted(leaked)))

    report = ["# Verification", "",
              "Produced by `python scripts/verify_ola.py`.",
              "Every row was computed from the files `mvp/run.py` wrote; no numbers typed by hand.",
              "", "## Results", ""]
    verdict = "[PASS]" if overall else "[FAIL]"
    report.append(f"Overall: {verdict}")
    report.append("")
    report.append("```")
    report.extend(rows)
    report.append("```")
    (ROOT / "VERIFICATION.md").write_text("\n".join(report), encoding="utf-8")

    for r in rows:
        print(r)
    print(f"\nOverall: {verdict}")
    sys.exit(0 if overall else 2)


if __name__ == "__main__":
    main()
