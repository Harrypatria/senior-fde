"""SYS-01 Eligibility gate + SYS-02 Network router."""
from __future__ import annotations

import pandas as pd

NETWORK_OUTAGE_THRESHOLD_MIN = 100


def split_exclusions(scoring: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    reasons = []
    for _, r in scoring.iterrows():
        rs = []
        if not bool(r["marketing_consent"]):
            rs.append("consent_withdrawn")
        if bool(r["vulnerability_flag"]):
            rs.append("vulnerable")
        if bool(r["open_complaint_flag"]):
            rs.append("open_complaint")
        reasons.append("|".join(rs))
    scoring = scoring.assign(_reason=reasons)
    excluded = scoring[scoring["_reason"] != ""][["customer_id", "_reason"]].copy()
    excluded = excluded.rename(columns={"_reason": "reason_code"})
    eligible = scoring[scoring["_reason"] == ""].drop(columns=["_reason"])
    return eligible.reset_index(drop=True), excluded.reset_index(drop=True)


def route_network(eligible: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    mask = eligible["network_outage_minutes_30d"] >= NETWORK_OUTAGE_THRESHOLD_MIN
    queue = eligible[mask][["customer_id", "network_outage_minutes_30d"]].copy()
    queue["routing_reason"] = "network_driven"
    remaining = eligible[~mask].reset_index(drop=True)
    return remaining, queue.reset_index(drop=True)
