"""SYS-07 run manifest + SYS-08 subgroup diagnostics."""
from __future__ import annotations
import hashlib, json, sklearn
from pathlib import Path
import pandas as pd

OUT_DIR = Path(__file__).resolve().parents[1] / "mvp" / "out"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def write_manifest(inputs: list[Path], outputs: list[Path], metrics: dict):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {
        "run_id": "fraud-queue-2025-11",
        "scoring_window": "2025-11-01 to 2025-11-30",
        "seed": 42,
        "classifier": "LogisticRegression(max_iter=1000, C=1.0, random_state=42)",
        "sklearn_version": sklearn.__version__,
        "queue_cap": 180,
        "review_cost_myr": 6.0,
        "friction_myr": 2.0,
        "recovery_rate": 0.65,
        "metrics": metrics,
        "inputs": {p.name: sha256(p) for p in inputs},
        "outputs": {p.name: sha256(p) for p in outputs},
    }
    path = OUT_DIR / "run_manifest.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    return path


def subgroup_tables(test_df: pd.DataFrame, p_test, queue_ids: set) -> dict:
    out = {}
    test_df = test_df.copy()
    test_df["in_queue"] = test_df["transaction_id"].isin(queue_ids).astype(int)
    test_df["p"] = p_test
    for col in ["customer_tier", "channel", "merchant_category", "country_mismatch"]:
        rows = []
        for key, grp in test_df.groupby(col):
            n = len(grp)
            pos = int(grp["confirmed_fraud"].sum())
            queued = int(grp["in_queue"].sum())
            prec = float((grp["in_queue"] & grp["confirmed_fraud"]).sum() / queued) if queued else 0.0
            rows.append({
                "subgroup": str(key),
                "test_rows": n,
                "positives": pos,
                "queued": queued,
                "precision_at_queued": round(prec, 4),
                "queue_share": round(queued / len(test_df), 4),
                "sparse": n < 30,
            })
        out[col] = rows
    return out


def write_model_card(metrics: dict, subgroups: dict, features_num, features_cat, features_bool):
    card = ["# Model card",
            "",
            "## Target",
            "confirmed_fraud (binary).",
            "",
            "## Time boundary",
            "Train event_month <= 2025-09, test event_month == 2025-10. Scoring window 2025-11.",
            "",
            "## Features (authorisation-time only)",
            f"Numeric: {', '.join(features_num)}",
            f"Categorical: {', '.join(features_cat)}",
            f"Boolean: {', '.join(features_bool)}",
            "",
            "## Forbidden features (enforced at construction)",
            "confirmed_fraud, fraud_loss_amount, dispute_*, chargeback_*.",
            "",
            "## Metrics on Oct 2025 held-out slice",
            f"- ROC-AUC: {metrics['roc_auc']:.4f}",
            f"- PR-AUC:  {metrics['pr_auc']:.4f}",
            f"- n_train: {metrics['n_train']}  n_test: {metrics['n_test']}",
            "",
            "## Subgroup diagnostics",
            "Precision at the rank the queue implies, and queue share, per subgroup on",
            "the Oct 2025 test slice. Subgroups with fewer than 30 rows are marked SPARSE.",
            "",
            ]
    for col, rows in subgroups.items():
        card.append(f"### By {col}")
        card.append("| subgroup | test_rows | positives | queued | precision_at_queued | queue_share | sparse |")
        card.append("| :-- | --: | --: | --: | --: | --: | :--: |")
        for r in rows:
            sparse = "SPARSE" if r["sparse"] else ""
            card.append(f"| {r['subgroup']} | {r['test_rows']} | {r['positives']} | {r['queued']} | "
                        f"{r['precision_at_queued']} | {r['queue_share']} | {sparse} |")
        card.append("")
    card += [
        "## Intended use",
        "A synthetic benchmark. Ranks transactions for human review only.",
        "Does not certify calibration, fairness or production readiness.",
        "",
    ]
    path = OUT_DIR / "model_card.md"
    path.write_text("\n".join(card), encoding="utf-8")
    return path


def write_decision_report(queue: pd.DataFrame, metrics: dict, summary: pd.DataFrame):
    rows = "".join(
        f"<tr><td>{r['rank']}</td><td>{r['transaction_id']}</td>"
        f"<td>MYR {r['amount']:.2f}</td><td>{r['fraud_probability']:.3f}</td>"
        f"<td>MYR {r['expected_net_value_myr']:.2f}</td>"
        f"<td>{r['reason_codes']}</td></tr>"
        for _, r in queue.head(20).iterrows()
    )
    html = f"""<!doctype html><html><head><meta charset="utf-8">
<title>Fraud investigation queue - 2025-11</title>
<style>body{{font-family:system-ui;margin:2rem;color:#0a0a0a}}
table{{border-collapse:collapse;width:100%}}
th,td{{padding:6px 10px;border-bottom:1px solid #e5e5e5;text-align:left}}
caption{{margin-bottom:8px;text-align:left;color:#525252}}
.note{{color:#525252;font-size:0.9rem}}</style></head>
<body><h1>Fraud investigation queue - 2025-11</h1>
<p class="note">Synthetic benchmark. Human review only. No automatic customer action.</p>
<h2>Queue</h2>
<p>{len(queue)} selected of up to 180.
ROC-AUC {metrics['roc_auc']:.3f}, PR-AUC {metrics['pr_auc']:.3f} on Oct 2025.</p>
<table><caption>Top 20 by expected net value</caption>
<thead><tr><th>rank</th><th>txn</th><th>amount</th><th>p</th>
<th>expected net (MYR)</th><th>reason codes</th></tr></thead>
<tbody>{rows}</tbody></table>
<h2>Unselected volume</h2>
<table><thead><tr><th>metric</th><th>value</th></tr></thead>
<tbody>{"".join(f"<tr><td>{r['metric']}</td><td>{r['value']}</td></tr>" for _, r in summary.iterrows())}</tbody></table>
</body></html>"""
    path = OUT_DIR / "decision_report.html"
    path.write_text(html, encoding="utf-8")
    return path
