"""Model bake-off on the same time-held split used by SYS-03.

Runs six candidates and reports AUC + Brier on Oct-Nov 2025. Documents why
the shipped model (LogisticRegression) was chosen: on this synthetic data,
raw feature correlations top out near 0.08, so tree models overfit noise and
a well-regularised linear model generalises best.

Run: python scripts/bakeoff.py
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    GradientBoostingClassifier,
    HistGradientBoostingClassifier,
    RandomForestClassifier,
)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from mvp.classifier import (  # noqa: E402
    FEATURE_ALLOWLIST_BOOL,
    FEATURE_ALLOWLIST_CAT,
    FEATURE_ALLOWLIST_NUM,
)
from mvp.normalise import normalise_usage  # noqa: E402


def main() -> int:
    hist = pd.read_csv(ROOT / "data" / "historical_training.csv")
    hist = normalise_usage(hist)
    for c in FEATURE_ALLOWLIST_BOOL:
        hist[c] = hist[c].astype(int)
    train = hist[hist["month"] < "2025-10-01"]
    test = hist[hist["month"] >= "2025-10-01"]
    feats = FEATURE_ALLOWLIST_NUM + FEATURE_ALLOWLIST_CAT + FEATURE_ALLOWLIST_BOOL
    pre = ColumnTransformer(
        [
            ("num", StandardScaler(), FEATURE_ALLOWLIST_NUM + FEATURE_ALLOWLIST_BOOL),
            ("cat", OneHotEncoder(handle_unknown="ignore"), FEATURE_ALLOWLIST_CAT),
        ]
    )

    models = {
        "LogisticRegression": LogisticRegression(max_iter=1000, random_state=42, C=1.0),
        "GradientBoosting(120,3,0.08)": GradientBoostingClassifier(
            n_estimators=120, max_depth=3, learning_rate=0.08, random_state=42
        ),
        "GradientBoosting(200,4,0.05)": GradientBoostingClassifier(
            n_estimators=200, max_depth=4, learning_rate=0.05, random_state=42
        ),
        "RandomForest(300,md=10)": RandomForestClassifier(
            n_estimators=300, max_depth=10, random_state=42, n_jobs=-1
        ),
        "HistGBM(300,0.05,md=6)": HistGradientBoostingClassifier(
            max_iter=300, learning_rate=0.05, max_depth=6, random_state=42
        ),
        "HistGBM(500,0.03,md=8,l2=1)": HistGradientBoostingClassifier(
            max_iter=500,
            learning_rate=0.03,
            max_depth=8,
            l2_regularization=1.0,
            random_state=42,
        ),
    }

    print(f"{'model':35s} {'AUC':>7s}  {'Brier':>7s}  {'sec':>5s}")
    print("-" * 60)
    results = []
    for name, clf in models.items():
        t0 = time.time()
        pipe = Pipeline([("pre", pre), ("clf", clf)])
        pipe.fit(train[feats], train["churn_next_30d"].astype(int))
        p = pipe.predict_proba(test[feats])[:, 1]
        auc = roc_auc_score(test["churn_next_30d"].astype(int), p)
        brier = brier_score_loss(test["churn_next_30d"].astype(int), p)
        dt = time.time() - t0
        results.append((name, auc, brier, dt))
        print(f"{name:35s} {auc:7.4f}  {brier:7.4f}  {dt:5.1f}")
    print()
    best = max(results, key=lambda r: r[1])
    print(f"Best: {best[0]}  AUC={best[1]:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
