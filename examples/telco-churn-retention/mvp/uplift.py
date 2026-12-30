"""SYS-04 Treatment responsiveness from the randomised experiment."""
from __future__ import annotations

import numpy as np
import pandas as pd

OFFERS = ("O10", "O15", "O25")
_BOOTSTRAP_ITERS = 300
_RNG = np.random.default_rng(42)


def _customer_arm_rates(exp: pd.DataFrame) -> pd.DataFrame:
    """Aggregate to one row per (customer_id, offer_id) averaged within customer."""
    return (
        exp.groupby(["customer_id", "offer_id", "service_type_segment"])[
            "observed_churn_next_30d"
        ]
        .mean()
        .reset_index()
    )


def estimate_uplift(experiment: pd.DataFrame) -> pd.DataFrame:
    """Return a frame with columns:
    service_type_segment, offer_id, uplift_mean, uplift_lo, uplift_hi, inconclusive.
    """
    agg = _customer_arm_rates(experiment)
    rows = []
    for seg, seg_df in agg.groupby("service_type_segment"):
        ctrl = seg_df[seg_df["offer_id"] == "CONTROL"]
        if ctrl.empty:
            continue
        ctrl_vals = ctrl["observed_churn_next_30d"].to_numpy()
        for offer in OFFERS:
            arm = seg_df[seg_df["offer_id"] == offer]
            if arm.empty:
                continue
            arm_vals = arm["observed_churn_next_30d"].to_numpy()
            mean = float(ctrl_vals.mean() - arm_vals.mean())
            # bootstrap at customer level (customers already aggregated above)
            draws = np.empty(_BOOTSTRAP_ITERS)
            for i in range(_BOOTSTRAP_ITERS):
                b_ctrl = _RNG.choice(ctrl_vals, size=len(ctrl_vals), replace=True)
                b_arm = _RNG.choice(arm_vals, size=len(arm_vals), replace=True)
                draws[i] = b_ctrl.mean() - b_arm.mean()
            lo = float(np.quantile(draws, 0.025))
            hi = float(np.quantile(draws, 0.975))
            rows.append(
                {
                    "service_type_segment": seg,
                    "offer_id": offer,
                    "uplift_mean": mean,
                    "uplift_lo": lo,
                    "uplift_hi": hi,
                    "inconclusive": lo <= 0.0 <= hi,
                    "n_control": int(len(ctrl_vals)),
                    "n_arm": int(len(arm_vals)),
                }
            )
    return pd.DataFrame(rows)
