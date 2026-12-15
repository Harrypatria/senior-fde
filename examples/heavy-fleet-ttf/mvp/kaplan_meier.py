#!/usr/bin/env python3
"""Zero-dependency Kaplan-Meier non-parametric survival estimator (right-censored)."""
from __future__ import annotations

from collections import defaultdict
from typing import Iterable


def fit_kaplan_meier(records: Iterable[tuple[float, int]]) -> dict:
    clean = [(float(t), int(e)) for t, e in records if float(t) > 0]
    if not clean:
        return {
            "curve": [{"hours": 0.0, "survival_prob": 1.0}],
            "median_ttf": 0.0,
            "total_runs": 0,
            "censored_runs": 0,
        }

    events_by_time: dict[float, list[int]] = defaultdict(lambda: [0, 0])
    for t, e in clean:
        if e == 1:
            events_by_time[t][0] += 1
        else:
            events_by_time[t][1] += 1

    at_risk = len(clean)
    survival = 1.0
    curve = [{"hours": 0.0, "survival_prob": 1.0}]
    median_ttf: float | None = None

    for t in sorted(events_by_time.keys()):
        failures, censored = events_by_time[t]
        if at_risk > 0 and failures > 0:
            survival *= 1.0 - (failures / at_risk)
        curve.append({"hours": round(t, 1), "survival_prob": round(survival, 4)})
        if median_ttf is None and survival <= 0.50:
            median_ttf = float(t)
        at_risk -= failures + censored

    if median_ttf is None:
        median_ttf = max(t for t, _ in clean)

    censored_count = sum(1 for _, e in clean if e == 0)
    return {
        "curve": curve,
        "median_ttf": round(median_ttf, 1),
        "total_runs": len(clean),
        "censored_runs": censored_count,
    }


def survival_at(curve: list[dict], hours: float) -> float:
    prob = 1.0
    for pt in curve:
        if pt["hours"] <= hours:
            prob = pt["survival_prob"]
        else:
            break
    return round(prob, 4)


if __name__ == "__main__":
    sample = [(2800, 1), (3400, 0), (4300, 1), (5100, 0), (6200, 1)]
    print(fit_kaplan_meier(sample))
