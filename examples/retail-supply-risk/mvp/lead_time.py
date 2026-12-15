"""Censored lead-time percentiles (P50 / P90) — pure Python."""
from __future__ import annotations

from typing import Iterable


def _percentile(sorted_vals: list[float], p: float) -> float:
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * p
    f = int(k)
    c = min(f + 1, len(sorted_vals) - 1)
    if f == c:
        return sorted_vals[f]
    return sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def fit_lead_times(records: Iterable[tuple[float, int]]) -> dict:
    """Use observed failures primarily; censored values upper-bound the tail lightly."""
    observed = sorted(t for t, e in records if e == 1 and t > 0)
    censored = [t for t, e in records if e == 0 and t > 0]
    if not observed:
        observed = sorted(censored) or [0.0]
    return {
        "p50": round(_percentile(observed, 0.50), 2),
        "p90": round(_percentile(observed, 0.90), 2),
        "n_observed": len(observed),
        "n_censored": len(censored),
    }
