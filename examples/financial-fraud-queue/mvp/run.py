"""End-to-end: train on historical, score November snapshot, emit 6 deliverables."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

from .load import load_training, load_scoring, DATA_DIR
from .classifier import train, score, NUM, CAT, BOOL
from .scorer import score_rows
from .selector import build_queue, not_selected_summary
from .manifest import write_manifest, subgroup_tables, write_model_card, write_decision_report, OUT_DIR


def _assert_no_evaluation_reads():
    """Fail-fast guard: no mvp module should attempt to open evaluation/."""
    this = Path(__file__).resolve()
    mvp_dir = this.parent
    bad_patterns = ("evaluation/hidden", "evaluation\\hidden", "evaluation/ANSWER",
                    "evaluation/SCORING", "evaluation/score_submission")
    for p in mvp_dir.glob("*.py"):
        if p.name == "run.py":
            continue
        text = p.read_text(encoding="utf-8")
        for pat in bad_patterns:
            if pat in text:
                raise RuntimeError(f"boundary leak: {p.name} references {pat}")


def main():
    _assert_no_evaluation_reads()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    hist = load_training()
    snap = load_scoring()

    pipe, metrics = train(hist)

    p = score(pipe, snap)
    scored = score_rows(snap, p)
    queue = build_queue(scored, snap)
    summary = not_selected_summary(scored, len(queue))

    queue_path = OUT_DIR / "investigation_queue.csv"
    summary_path = OUT_DIR / "not_selected_summary.csv"
    queue.to_csv(queue_path, index=False)
    summary.to_csv(summary_path, index=False)

    # subgroup diagnostics on the Oct 2025 test slice
    hist = hist.copy()
    if "event_month" not in hist.columns:
        hist["event_month"] = pd.to_datetime(hist["event_timestamp"]).dt.strftime("%Y-%m")
    test_df = hist[hist["event_month"] == "2025-10"].copy()
    p_test = score(pipe, test_df)
    # queue_ids from the scoring batch (Nov). Use Oct rows vs Oct threshold for the card.
    threshold = scored["expected_net_value_myr"].iloc[len(queue) - 1] if len(queue) else 0.0
    test_scored = test_df.assign(
        expected_net_value_myr=p_test * test_df["amount"] * 0.65 - 6.0 - (1 - p_test) * 2.0
    )
    queue_ids = set(test_scored[test_scored["expected_net_value_myr"] >= threshold]["transaction_id"])
    subgroups = subgroup_tables(test_df, p_test, queue_ids)

    card_path = write_model_card(metrics, subgroups, NUM, CAT, BOOL)
    report_path = write_decision_report(queue, metrics, summary)

    inputs = [
        DATA_DIR / "historical_training.csv",
        DATA_DIR / "scoring_snapshot.csv",
        DATA_DIR / "scoring_device_signals.csv",
        DATA_DIR / "operating_policy.csv",
    ]
    outputs = [queue_path, summary_path, card_path, report_path]
    manifest_path = write_manifest(inputs, outputs, metrics)

    print(f"queue: {len(queue)} rows  ROC-AUC: {metrics['roc_auc']:.4f}  PR-AUC: {metrics['pr_auc']:.4f}")
    print(f"manifest: {manifest_path}")
    return {
        "queue": queue_path,
        "summary": summary_path,
        "card": card_path,
        "report": report_path,
        "manifest": manifest_path,
        "metrics": metrics,
    }


if __name__ == "__main__":
    main()
