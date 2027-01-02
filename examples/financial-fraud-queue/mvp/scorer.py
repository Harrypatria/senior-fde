"""SYS-04 expected net value formula."""
from __future__ import annotations
import pandas as pd
import numpy as np

REVIEW_COST_MYR = 6.0
FRICTION_MYR = 2.0
RECOVERY_RATE = 0.65


def score_rows(snap: pd.DataFrame, p: np.ndarray) -> pd.DataFrame:
    out = snap[["transaction_id", "amount"]].copy()
    out["fraud_probability"] = p
    out["expected_recoverable_loss_myr"] = np.minimum(
        p * out["amount"] * RECOVERY_RATE,
        out["amount"] * RECOVERY_RATE,
    )
    out["review_cost_myr"] = REVIEW_COST_MYR
    out["expected_false_positive_friction_myr"] = (1 - p) * FRICTION_MYR
    out["expected_net_value_myr"] = (
        out["expected_recoverable_loss_myr"]
        - out["review_cost_myr"]
        - out["expected_false_positive_friction_myr"]
    )
    return out
