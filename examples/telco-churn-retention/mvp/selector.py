"""SYS-05 Budget-constrained selector + SYS-06 replay key."""
from __future__ import annotations

import hashlib

import pandas as pd

BUDGET_MYR = 18000.0
CONTACT_COST_MYR = 3.0
HORIZON_MONTHS = 3


def replay_key(customer_id: str, scoring_date: str, offer_id: str) -> str:
    raw = f"{customer_id}|{scoring_date}|{offer_id}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def _service_segment(service_type: str) -> str:
    # Experiment uses segments that match service_type directly in this dataset.
    return service_type


def select(
    scoring_eligible: pd.DataFrame,
    p_baseline: pd.Series,
    uplift: pd.DataFrame,
    offers: pd.DataFrame,
    scoring_date: str,
) -> pd.DataFrame:
    offer_cost = dict(zip(offers["offer_id"], offers["operator_cost_myr"].astype(float)))
    uplift_by = {
        (r["service_type_segment"], r["offer_id"]): r
        for _, r in uplift.iterrows()
    }
    candidates = []
    for _, row in scoring_eligible.iterrows():
        cid = row["customer_id"]
        seg = _service_segment(row["service_type"])
        p = float(p_baseline.get(cid, 0.0))
        margin = float(row["monthly_contribution_margin_myr"])
        best = None
        for offer_id, cost in offer_cost.items():
            u = uplift_by.get((seg, offer_id))
            if u is None or bool(u["inconclusive"]):
                continue
            uplift_mean = float(u["uplift_mean"])
            # per scoring protocol: expected_net = P(retained | offer) * horizon * margin - costs
            # scale segment ATE by individual baseline risk so high-risk + high-margin wins
            personalisation = p / 0.08 if 0.08 > 0 else 1.0
            personal_uplift = max(0.0, uplift_mean * personalisation)
            expected_net = (
                personal_uplift * HORIZON_MONTHS * margin - cost - CONTACT_COST_MYR
            )
            if expected_net <= 0:
                continue
            if best is None or expected_net > best["expected_net_myr"]:
                best = {
                    "customer_id": cid,
                    "offer_id": offer_id,
                    "p_baseline": p,
                    "uplift": uplift_mean,
                    "expected_net_myr": expected_net,
                    "offer_cost_myr": cost,
                    "contact_cost_myr": CONTACT_COST_MYR,
                    "decision_reason": f"net_positive_uplift_{offer_id}",
                }
        if best is not None:
            candidates.append(best)
    if not candidates:
        return pd.DataFrame(
            columns=[
                "customer_id",
                "offer_id",
                "p_baseline",
                "uplift",
                "expected_net_myr",
                "offer_cost_myr",
                "contact_cost_myr",
                "decision_reason",
                "replay_key",
            ]
        )
    cand_df = pd.DataFrame(candidates).sort_values(
        by=["expected_net_myr", "customer_id"], ascending=[False, True]
    )
    spent = 0.0
    chosen = []
    for _, r in cand_df.iterrows():
        row_cost = float(r["offer_cost_myr"]) + CONTACT_COST_MYR
        if spent + row_cost > BUDGET_MYR:
            continue
        spent += row_cost
        chosen.append(r)
    out = pd.DataFrame(chosen).reset_index(drop=True)
    out["replay_key"] = [
        replay_key(r["customer_id"], scoring_date, r["offer_id"])
        for _, r in out.iterrows()
    ]
    return out
