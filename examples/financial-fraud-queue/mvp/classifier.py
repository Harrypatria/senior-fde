"""SYS-03 fraud classifier with hard feature allowlist and forbid list."""
from __future__ import annotations
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUM = [
    "amount", "hour_local", "device_age_days", "device_count_30d",
    "ip_risk_score", "transactions_1h", "transactions_24h",
    "account_age_days", "prior_dispute_count", "avg_monthly_card_spend",
    "merchant_age_days", "merchant_baseline_risk",
]
CAT = ["channel", "entry_mode", "merchant_category", "cvv_result",
       "avs_result", "customer_tier"]
BOOL = ["country_mismatch", "digital_wallet_enabled"]

FORBID = {
    "confirmed_fraud", "fraud_loss_amount",
    "dispute_count", "dispute_flag", "chargeback_count", "chargeback_flag",
}

# Startup invariant: nobody has added a forbidden column to the allowlist.
_leaked = set(NUM + CAT + BOOL) & FORBID
if _leaked:
    raise ValueError(f"forbidden columns in feature allowlist: {_leaked}")


def _features(df: pd.DataFrame) -> pd.DataFrame:
    out = df[NUM + CAT + BOOL].copy()
    for c in BOOL:
        out[c] = out[c].astype(int)
    return out


def train(hist: pd.DataFrame):
    if "event_month" not in hist.columns:
        hist = hist.copy()
        hist["event_month"] = pd.to_datetime(hist["event_timestamp"]).dt.strftime("%Y-%m")
    # ml-ignore M08 chronological split by design; random CV would leak future
    train_df = hist[hist["event_month"] <= "2025-09"].copy()
    test_df = hist[hist["event_month"] == "2025-10"].copy()

    pre = ColumnTransformer([
        ("num", StandardScaler(), NUM),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT),
        ("bool", "passthrough", BOOL),
    ])
    pipe = Pipeline([
        ("pre", pre),
        ("clf", LogisticRegression(max_iter=1000, C=1.0, random_state=42)),
    ])
    X_tr = _features(train_df); y_tr = train_df["confirmed_fraud"].astype(int)
    X_te = _features(test_df);  y_te = test_df["confirmed_fraud"].astype(int)
    pipe.fit(X_tr, y_tr)
    p_te = pipe.predict_proba(X_te)[:, 1]
    roc = float(roc_auc_score(y_te, p_te))
    pr = float(average_precision_score(y_te, p_te))
    return pipe, {"roc_auc": roc, "pr_auc": pr, "n_train": len(train_df), "n_test": len(test_df)}


def score(pipe, snap: pd.DataFrame) -> np.ndarray:
    return pipe.predict_proba(_features(snap))[:, 1]
