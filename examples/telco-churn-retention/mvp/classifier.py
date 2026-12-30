"""SYS-03 Baseline churn classifier."""
from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .normalise import normalise_usage

FEATURE_ALLOWLIST_NUM = [
    "tenure_months",
    "monthly_revenue_myr",
    "monthly_contribution_margin_myr",
    "network_outage_minutes_30d",
    "complaints_90d",
    "support_contacts_90d",
    "bill_amount_myr",
    "usage_value_mb",
    "data_sessions",
    "voice_minutes",
    "roaming_days",
    "app_logins_30d",
    "price_sensitivity_index",
    "network_quality_index",
]
FEATURE_ALLOWLIST_CAT = ["service_type", "contract_type"]
FEATURE_ALLOWLIST_BOOL = [
    "late_payment_flag",
    "bill_shock_flag",
    "billing_dispute_flag",
]
# Post-decision names that must never appear.
FORBIDDEN = {
    "post_decision_disconnect_request",
    "post_decision_disconnect_request_date",
    "final_account_status",
    "contract_end_month_index",
}


def _check_no_post_decision(cols: list[str]) -> None:
    bad = [c for c in cols if c in FORBIDDEN]
    if bad:
        raise ValueError(f"post-decision feature leaked: {bad!r}")


def _prepare(df: pd.DataFrame) -> pd.DataFrame:
    df = normalise_usage(df)
    for c in FEATURE_ALLOWLIST_BOOL:
        df[c] = df[c].astype(int)
    return df


def train(historical: pd.DataFrame) -> tuple[Pipeline, dict]:
    historical = _prepare(historical)
    _check_no_post_decision(list(historical.columns))
    # ml-ignore M08 time-held split by design; CV across months would leak future info
    train_df = historical[historical["month"] < "2025-10-01"].copy()
    test_df = historical[historical["month"] >= "2025-10-01"].copy()
    feats = FEATURE_ALLOWLIST_NUM + FEATURE_ALLOWLIST_CAT + FEATURE_ALLOWLIST_BOOL
    pre = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), FEATURE_ALLOWLIST_NUM + FEATURE_ALLOWLIST_BOOL),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore"),
                FEATURE_ALLOWLIST_CAT,
            ),
        ]
    )
    pipe = Pipeline(
        [
            ("pre", pre),
            (
                "clf",
                GradientBoostingClassifier(
                    n_estimators=120,
                    max_depth=3,
                    learning_rate=0.08,
                    random_state=42,
                ),
            ),
        ]
    )
    y = train_df["churn_next_30d"].astype(int).to_numpy()
    pipe.fit(train_df[feats], y)
    proba = pipe.predict_proba(test_df[feats])[:, 1]
    y_test = test_df["churn_next_30d"].astype(int).to_numpy()
    metrics = {
        "auc": float(roc_auc_score(y_test, proba)),
        "brier": float(brier_score_loss(y_test, proba)),
        "n_train": int(len(train_df)),
        "n_test": int(len(test_df)),
    }
    return pipe, metrics


def score(pipe: Pipeline, scoring_df: pd.DataFrame) -> pd.Series:
    scoring_df = _prepare(scoring_df.copy())
    feats = FEATURE_ALLOWLIST_NUM + FEATURE_ALLOWLIST_CAT + FEATURE_ALLOWLIST_BOOL
    return pd.Series(
        pipe.predict_proba(scoring_df[feats])[:, 1],
        index=scoring_df["customer_id"].to_numpy(),
    )
