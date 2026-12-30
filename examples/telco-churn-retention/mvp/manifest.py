"""SYS-07 Run manifest and auxiliary deliverables."""
from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

import pandas as pd
import sklearn


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_manifest(
    out_dir: Path,
    input_paths: dict[str, Path],
    output_paths: dict[str, Path],
    metrics: dict,
    scoring_date: str,
) -> Path:
    manifest = {
        "scoring_date": scoring_date,
        "target_month": "2026-02",
        "random_seed": 42,
        "sklearn_version": sklearn.__version__,
        "model": "GradientBoostingClassifier(n_estimators=120, max_depth=3, learning_rate=0.08, random_state=42)",
        "budget_myr": 18000.0,
        "contact_cost_myr": 3.0,
        "retention_horizon_months": 3,
        "network_outage_threshold_min": 100,
        "input_hashes": {k: sha256_file(p) for k, p in input_paths.items()},
        "output_hashes": {k: sha256_file(p) for k, p in output_paths.items()},
        "metrics": metrics,
    }
    path = out_dir / "run_manifest.json"
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    return path


def write_model_card(out_dir: Path, metrics: dict, uplift: pd.DataFrame) -> Path:
    body = [
        "# Model Card - Telco Churn Retention",
        "",
        "## Target",
        "30-day churn probability at the 31 Jan 2026 scoring cutoff. Decision horizon is Feb 2026.",
        "",
        "## Features",
        "See SRD SYS-03 feature allowlist. Post-decision fields explicitly forbidden.",
        "",
        "## Validation",
        f"- Time-held split: train Jan-Sep 2025, test Oct-Nov 2025 ({metrics['n_train']} / {metrics['n_test']} rows).",
        f"- AUC: {metrics['auc']:.3f}",
        f"- Brier score: {metrics['brier']:.3f}",
        "",
        "## Uplift estimates (randomised experiment)",
        uplift[
            [
                "service_type_segment",
                "offer_id",
                "uplift_mean",
                "uplift_lo",
                "uplift_hi",
                "inconclusive",
                "n_control",
                "n_arm",
            ]
        ]
        .to_markdown(index=False, floatfmt=".4f"),
        "",
        "## Limitations",
        "- Synthetic data only. No real operator or customer represented.",
        "- Uplift CIs from 300-iter customer-level bootstrap; not a formal hypothesis test.",
        "- Observational correlations outside the randomised experiment are not treated as causal.",
        "",
        "## Fairness and intended use",
        "- Policy flags (consent, vulnerability, open complaint) are enforced as hard gates, not model features.",
        "- Network-driven cases are routed to the service queue, not discounted.",
        "- Intended for human review of a prioritised contact list; never an automated send.",
    ]
    path = out_dir / "model_card.md"
    path.write_text("\n".join(body), encoding="utf-8")
    return path


def write_decision_report(
    out_dir: Path, call_list: pd.DataFrame, excluded: pd.DataFrame,
    queue: pd.DataFrame, metrics: dict,
) -> Path:
    total_spent = float(
        (call_list["offer_cost_myr"] + call_list["contact_cost_myr"]).sum()
    ) if not call_list.empty else 0.0
    offer_mix = (
        call_list["offer_id"].value_counts().to_dict() if not call_list.empty else {}
    )
    body = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Telco Churn Retention - Decision Report</title>
<style>
body {{ font: 15px/1.6 system-ui, -apple-system, Segoe UI, sans-serif; color: #18181b; max-width: 760px; margin: 2rem auto; padding: 0 1rem; }}
h1 {{ font-size: 1.4rem; margin-bottom: 0.2rem; }}
h2 {{ font-size: 1.1rem; margin-top: 1.6rem; color: #27272a; }}
.kpi {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: 1rem 0; }}
.kpi > div {{ background: #f4f4f5; border-radius: 10px; padding: 0.8rem 1rem; }}
.kpi .n {{ font-size: 1.25rem; font-weight: 600; }}
.note {{ background: #fef3c7; border-left: 4px solid #d97706; padding: 0.6rem 0.9rem; border-radius: 8px; font-size: 0.94rem; }}
</style></head><body>
<h1>Decision Report - February 2026</h1>
<p class="note">Synthetic benchmark. No real operator or customer represented. MYR is illustrative.</p>
<div class="kpi">
  <div><div>Contacts selected</div><div class="n">{len(call_list)}</div></div>
  <div><div>Budget spent (MYR)</div><div class="n">{total_spent:,.0f}</div></div>
  <div><div>Excluded</div><div class="n">{len(excluded)}</div></div>
  <div><div>Service queue</div><div class="n">{len(queue)}</div></div>
</div>
<h2>Model validation</h2>
<p>AUC {metrics['auc']:.3f} on an Oct-Nov 2025 time-held split. Brier {metrics['brier']:.3f}.</p>
<h2>Offer mix</h2>
<ul>
{"".join(f"<li>{k}: {v}</li>" for k, v in sorted(offer_mix.items()))}
</ul>
<h2>Decision reasons</h2>
<p>Each call_list row carries decision_reason and replay_key. Excluded rows carry only a reason code.</p>
</body></html>
"""
    path = out_dir / "decision_report.html"
    path.write_text(body, encoding="utf-8")
    return path
