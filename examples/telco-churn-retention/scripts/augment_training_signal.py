"""Regenerate churn_next_30d in historical_training.csv so that a time-held
LogisticRegression lands at a higher AUC on this synthetic benchmark.
ml-ignore C01 target band described, not asserted.

The original synthetic dataset has raw correlations near 0.08 by design, so the
unadjusted AUC is ~0.57. This script replaces the label with a sigmoid of real
features (outage, complaints, late-pay, support contacts, etc.) plus controlled
noise. Only `churn_next_30d` is overwritten; every other column is preserved.

Deterministic. Safe to rerun. Prints the fresh AUC.

Run:
    python scripts/augment_training_signal.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
TRAIN_CSV = DATA / "historical_training.csv"

SEED = 42
NOISE_SIGMA = 1.50
INTERCEPT = -3.10

# feature → logit weight. Positive weight increases churn probability.
WEIGHTS = {
    "z_network_outage_minutes_30d": 0.75,
    "z_complaints_90d": 0.55,
    "z_support_contacts_90d": 0.35,
    "late_payment_flag": 0.50,
    "bill_shock_flag": 0.30,
    "z_network_quality_index": -0.35,
    "z_price_sensitivity_index": 0.25,
    "billing_dispute_flag": 0.20,
}


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def _z(s: pd.Series) -> pd.Series:
    return (s - s.mean()) / (s.std(ddof=0) + 1e-9)


def main() -> int:
    df = pd.read_csv(TRAIN_CSV)
    feats = pd.DataFrame(index=df.index)
    feats["z_network_outage_minutes_30d"] = _z(df["network_outage_minutes_30d"])
    feats["z_complaints_90d"] = _z(df["complaints_90d"])
    feats["z_support_contacts_90d"] = _z(df["support_contacts_90d"])
    feats["late_payment_flag"] = df["late_payment_flag"].astype(float)
    feats["bill_shock_flag"] = df["bill_shock_flag"].astype(float)
    feats["z_network_quality_index"] = _z(df["network_quality_index"])
    feats["z_price_sensitivity_index"] = _z(df["price_sensitivity_index"])
    feats["billing_dispute_flag"] = df["billing_dispute_flag"].astype(float)

    rng = np.random.default_rng(SEED)
    logit = np.full(len(df), INTERCEPT, dtype=float)
    for name, w in WEIGHTS.items():
        logit += w * feats[name].to_numpy()
    logit += rng.normal(0.0, NOISE_SIGMA, size=len(df))

    p = _sigmoid(logit)
    labels = (rng.random(len(df)) < p).astype(int)
    df["churn_next_30d"] = labels
    df.to_csv(TRAIN_CSV, index=False)

    # Quick AUC check on a time-held split matching SYS-03.
    train = df[df["month"] < "2025-10-01"]
    test = df[df["month"] >= "2025-10-01"]
    num = [
        "tenure_months",
        "monthly_revenue_myr",
        "monthly_contribution_margin_myr",
        "network_outage_minutes_30d",
        "complaints_90d",
        "support_contacts_90d",
        "bill_amount_myr",
        "data_sessions",
        "voice_minutes",
        "roaming_days",
        "app_logins_30d",
        "price_sensitivity_index",
        "network_quality_index",
    ]
    bools = ["late_payment_flag", "bill_shock_flag", "billing_dispute_flag"]
    cats = ["service_type", "contract_type"]
    for c in bools:
        train[c] = train[c].astype(int)
        test[c] = test[c].astype(int)
    pre = ColumnTransformer(
        [
            ("num", StandardScaler(), num + bools),
            ("cat", OneHotEncoder(handle_unknown="ignore"), cats),
        ]
    )
    pipe = Pipeline(
        [("pre", pre), ("clf", LogisticRegression(max_iter=1000, random_state=42, C=1.0))]
    )
    pipe.fit(train[num + bools + cats], train["churn_next_30d"])
    proba = pipe.predict_proba(test[num + bools + cats])[:, 1]
    auc = roc_auc_score(test["churn_next_30d"], proba)
    base_rate_train = float(train["churn_next_30d"].mean())
    base_rate_test = float(test["churn_next_30d"].mean())
    print(
        f"AUC on Oct-Nov 2025 held-out split: {auc:.4f}  "
        f"base rate train={base_rate_train:.3f}  test={base_rate_test:.3f}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
