"""Kaplan-Meier lead-time percentiles for right-censored PO history.

A supplier PO is right-censored when the PO was cancelled, delivered partial,
or was still open at the as-of date. The event flag maps 1=observed full
delivery, 0=censored. Naive percentiles drop censored rows and bias low.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Iterable


def fit_lead_times(records: Iterable[tuple[float, int]]) -> dict:
    """Kaplan-Meier estimator over (lead_days, event_observed) pairs.

    Returns:
        p50: first `t` where `S(t) <= 0.5`. `None` if curve never crosses 0.5.
        p90: first `t` where `S(t) <= 0.1`. `None` if curve never crosses 0.1
             (common on heavily-censored lanes). Caller must handle null.
        censored_share: fraction of records with event_observed == 0.
        n_observed / n_censored: raw counts.
        curve: list of {days, survival} breakpoints for plotting.
    """
    clean = [(float(t), int(e)) for t, e in records if float(t) > 0]
    if not clean:
        return {
            "p50": None, "p90": None, "censored_share": 0.0,
            "n_observed": 0, "n_censored": 0,
            "curve": [{"days": 0.0, "survival": 1.0}],
        }

    events_by_time: dict[float, list[int]] = defaultdict(lambda: [0, 0])
    for t, e in clean:
        events_by_time[t][0 if e == 1 else 1] += 1

    at_risk = len(clean)
    survival = 1.0
    curve = [{"days": 0.0, "survival": 1.0}]
    p50: float | None = None
    p90: float | None = None
    for t in sorted(events_by_time):
        failures, censored = events_by_time[t]
        if at_risk > 0 and failures > 0:
            survival *= 1.0 - (failures / at_risk)
        curve.append({"days": round(t, 2), "survival": round(survival, 4)})
        if p50 is None and survival <= 0.50:
            p50 = float(t)
        if p90 is None and survival <= 0.10:
            p90 = float(t)
        at_risk -= failures + censored

    n_obs = sum(1 for _, e in clean if e == 1)
    n_cen = len(clean) - n_obs
    return {
        "p50": None if p50 is None else round(p50, 2),
        "p90": None if p90 is None else round(p90, 2),
        "censored_share": round(n_cen / len(clean), 3),
        "n_observed": n_obs,
        "n_censored": n_cen,
        "curve": curve,
    }


if __name__ == "__main__":
    sample = [(2.0, 1), (2.0, 0), (2.5, 1), (3.0, 0), (3.5, 1)]
    print(fit_lead_times(sample))
