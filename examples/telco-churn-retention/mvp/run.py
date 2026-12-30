"""End-to-end orchestrator producing all six deliverables.

This module is the single entry point. It must NOT read anything under
`../evaluation/`. Only `scripts/verify_ola.py` may cross that boundary.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from .classifier import score as score_customers
from .classifier import train as train_classifier
from .eligibility import route_network, split_exclusions
from .manifest import (
    write_decision_report,
    write_manifest,
    write_model_card,
)
from .normalise import normalise_usage
from .selector import select
from .uplift import estimate_uplift

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "mvp" / "out"
SCORING_DATE = "2026-01-31"


def _assert_no_evaluation_reads() -> None:
    guard = ROOT / "evaluation"
    if not guard.exists():
        return
    # Boundary guard: MVP source must not reference the evaluation path.
    for mod in Path(__file__).parent.glob("*.py"):
        text = mod.read_text(encoding="utf-8")
        if "evaluation" in text.lower() and mod.name != "run.py":
            raise RuntimeError(
                f"boundary leak: {mod.name} references the evaluation/ folder"
            )


def main() -> int:
    _assert_no_evaluation_reads()
    OUT.mkdir(exist_ok=True)

    scoring = pd.read_csv(DATA / "scoring_snapshot.csv")
    scoring = normalise_usage(scoring)

    eligible, excluded = split_exclusions(scoring)
    eligible_after_queue, queue = route_network(eligible)

    historical = pd.read_csv(DATA / "historical_training.csv")
    pipe, metrics = train_classifier(historical)
    p_baseline = score_customers(pipe, eligible_after_queue)

    experiment = pd.read_csv(DATA / "historical_offer_experiment.csv")
    uplift = estimate_uplift(experiment)

    offers = pd.read_csv(DATA / "offer_catalogue.csv")
    call_list = select(eligible_after_queue, p_baseline, uplift, offers, SCORING_DATE)

    call_list_path = OUT / "call_list.csv"
    queue_path = OUT / "service_action_queue.csv"
    excluded_path = OUT / "excluded_customers.csv"

    call_list.to_csv(call_list_path, index=False)
    queue.to_csv(queue_path, index=False)
    excluded.to_csv(excluded_path, index=False)

    model_card_path = write_model_card(OUT, metrics, uplift)
    decision_report_path = write_decision_report(
        OUT, call_list, excluded, queue, metrics
    )

    input_paths = {
        "scoring_snapshot.csv": DATA / "scoring_snapshot.csv",
        "historical_training.csv": DATA / "historical_training.csv",
        "historical_offer_experiment.csv": DATA / "historical_offer_experiment.csv",
        "offer_catalogue.csv": DATA / "offer_catalogue.csv",
    }
    output_paths = {
        "call_list.csv": call_list_path,
        "service_action_queue.csv": queue_path,
        "excluded_customers.csv": excluded_path,
        "model_card.md": model_card_path,
        "decision_report.html": decision_report_path,
    }
    manifest_path = write_manifest(
        OUT, input_paths, output_paths, metrics, SCORING_DATE
    )

    total_spent = (
        float((call_list["offer_cost_myr"] + call_list["contact_cost_myr"]).sum())
        if not call_list.empty
        else 0.0
    )
    print(
        f"call_list: {len(call_list)} rows  spent: MYR {total_spent:,.0f}  "
        f"excluded: {len(excluded)}  service_queue: {len(queue)}  "
        f"AUC: {metrics['auc']:.3f}"
    )
    print(f"manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
