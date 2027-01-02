"""SYS-02 queue capacity + SYS-05 replay key."""
from __future__ import annotations
import pandas as pd
from .reasons import reason_codes

CAP = 180
REPLAY_PREFIX = "fraud-review:2025-11:"


def build_queue(scored: pd.DataFrame, snap: pd.DataFrame) -> pd.DataFrame:
    eligible = scored[scored["expected_net_value_myr"] >= 0].copy()
    # stable order: highest expected net first, ties broken by transaction_id
    eligible = eligible.sort_values(
        ["expected_net_value_myr", "transaction_id"],
        ascending=[False, True],
    ).head(CAP).reset_index(drop=True)
    eligible["rank"] = eligible.index + 1
    snap_lut = snap.set_index("transaction_id")
    eligible["reason_codes"] = [
        reason_codes(snap_lut.loc[tid]) for tid in eligible["transaction_id"]
    ]
    eligible["replay_key"] = REPLAY_PREFIX + eligible["transaction_id"].astype(str)
    cols = [
        "transaction_id", "rank", "amount", "fraud_probability",
        "expected_recoverable_loss_myr", "review_cost_myr",
        "expected_false_positive_friction_myr", "expected_net_value_myr",
        "reason_codes", "replay_key",
    ]
    return eligible[cols]


def not_selected_summary(scored: pd.DataFrame, queue_len: int) -> pd.DataFrame:
    total = len(scored)
    positive_net = int((scored["expected_net_value_myr"] >= 0).sum())
    return pd.DataFrame([
        {"metric": "scored_total", "value": total},
        {"metric": "expected_net_non_negative", "value": positive_net},
        {"metric": "queue_cap", "value": CAP},
        {"metric": "selected", "value": queue_len},
        {"metric": "not_selected", "value": total - queue_len},
    ])
