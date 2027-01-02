"""Load and join participant data. Never touch evaluation/."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

FORBIDDEN_DIR = "evaluation"


def _guard(p: Path) -> Path:
    if FORBIDDEN_DIR in p.parts:
        raise RuntimeError(f"boundary leak: {p} touches evaluation/")
    return p


def load_training() -> pd.DataFrame:
    hist = pd.read_csv(_guard(DATA_DIR / "historical_training.csv"))
    dev = pd.read_csv(_guard(DATA_DIR / "device_signals.csv"))
    return hist.merge(dev, on="transaction_id", how="left", suffixes=("", "_dev"))


def load_scoring() -> pd.DataFrame:
    snap = pd.read_csv(_guard(DATA_DIR / "scoring_snapshot.csv"))
    dev = pd.read_csv(_guard(DATA_DIR / "scoring_device_signals.csv"))
    return snap.merge(dev, on="transaction_id", how="left", suffixes=("", "_dev"))


def load_policy() -> dict:
    pol = pd.read_csv(_guard(DATA_DIR / "operating_policy.csv")).iloc[0].to_dict()
    return pol
