"""SYS-08 Usage normaliser: convert GB rows to MB in place."""
from __future__ import annotations

import pandas as pd


def to_mb(usage_value_raw: float, usage_unit: str) -> float:
    if usage_unit == "GB":
        return float(usage_value_raw) * 1024.0
    if usage_unit == "MB":
        return float(usage_value_raw)
    raise ValueError(f"unknown usage_unit: {usage_unit!r}")


def normalise_usage(df: pd.DataFrame) -> pd.DataFrame:
    if "usage_value_raw" not in df.columns or "usage_unit" not in df.columns:
        return df
    out = df.copy()
    out["usage_value_mb"] = [
        to_mb(v, u) for v, u in zip(out["usage_value_raw"], out["usage_unit"])
    ]
    return out
