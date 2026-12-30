#!/usr/bin/env python3
"""Evaluate a participant retention submission against hidden synthetic outcomes."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd

OFFERS = {
    "O10": ("churn_with_O10", "p_churn_with_O10", 18.0),
    "O15": ("churn_with_O15", "p_churn_with_O15", 29.0),
    "O25": ("churn_with_O25", "p_churn_with_O25", 51.0),
}
CONTACT_COST = 3.0
BUDGET = 18000.0
HORIZON_MONTHS = 3
NETWORK_THRESHOLD = 100
SEED = 20261231

def _read_required(path: Path, required: set[str]) -> pd.DataFrame:
    if not path.exists():
        raise ValueError(f"Missing required file: {path.name}")
    frame = pd.read_csv(path)
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"{path.name} missing columns: {sorted(missing)}")
    return frame

def _bool_series(s: pd.Series) -> pd.Series:
    if s.dtype == bool:
        return s
    mapping = {"true": True, "false": False, "1": True, "0": False}
    out = s.astype(str).str.strip().str.lower().map(mapping)
    if out.isna().any():
        raise ValueError(f"Cannot parse boolean values in {s.name}")
    return out.astype(bool)

def _score_arm(frame: pd.DataFrame, offer_ids: list[str]) -> dict:
    """Score rows with an assigned offer list; frame must contain truth + margin."""
    work = frame.copy()
    work["offer_id"] = offer_ids
    selected = []
    selected_prob = []
    selected_cost = []
    for offer in work["offer_id"].astype(str):
        if offer not in OFFERS:
            raise ValueError(f"Unknown offer: {offer}")
        outcome_col, prob_col, cost = OFFERS[offer]
        selected.append(outcome_col)
        selected_prob.append(prob_col)
        selected_cost.append(cost)
    work["chosen_churn"] = [int(row[col]) for (_, row), col in zip(work.iterrows(), selected)]
    work["chosen_probability"] = [float(row[col]) for (_, row), col in zip(work.iterrows(), selected_prob)]
    work["offer_cost_myr"] = selected_cost
    work["saved_margin_myr"] = (
        (work["churn_without_offer"].astype(int) == 1)
        & (work["chosen_churn"] == 0)
    ) * HORIZON_MONTHS * work["monthly_contribution_margin_myr"]
    work["net_margin_myr"] = work["saved_margin_myr"] - work["offer_cost_myr"] - CONTACT_COST
    return {
        "contacts": int(len(work)),
        "spend_myr": float((work["offer_cost_myr"] + CONTACT_COST).sum()),
        "realised_saved_margin_myr": float(work["saved_margin_myr"].sum()),
        "realised_net_margin_myr": float(work["net_margin_myr"].sum()),
        "expected_net_margin_myr": float((
            (work["p_churn_without_offer"] - work["chosen_probability"])
            * HORIZON_MONTHS * work["monthly_contribution_margin_myr"]
            - work["offer_cost_myr"] - CONTACT_COST
        ).sum()),
        "customers_harmed_probability": int((work["chosen_probability"] > work["p_churn_without_offer"]).sum()),
    }

def evaluate_submission(submission_dir: str | Path, evaluator_data_dir: str | Path) -> dict:
    sub = Path(submission_dir)
    root = Path(evaluator_data_dir)
    calls = _read_required(sub / "call_list.csv", {
        "customer_id", "offer_id", "baseline_churn_probability",
        "estimated_incremental_retention", "expected_net_margin_myr",
        "decision_reason", "policy_eligible", "replay_key"
    })
    service = _read_required(sub / "service_action_queue.csv", {"customer_id", "reason"})
    _read_required(sub / "excluded_customers.csv", {"customer_id", "reason_code"})
    for fname in ["model_card.md", "decision_report.html", "run_manifest.json"]:
        if not (sub / fname).exists():
            raise ValueError(f"Missing required deliverable: {fname}")

    snapshot = _read_required(root / "scoring_snapshot.csv", {
        "customer_id", "marketing_consent", "vulnerability_flag",
        "open_complaint_flag", "network_outage_minutes_30d",
        "monthly_contribution_margin_myr"
    })
    truth = _read_required(root / "hidden" / "scoring_potential_outcomes.csv", {
        "customer_id", "churn_without_offer", "p_churn_without_offer",
        "churn_with_O10", "churn_with_O15", "churn_with_O25",
        "p_churn_with_O10", "p_churn_with_O15", "p_churn_with_O25"
    })
    if calls["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer_id in call_list.csv")
    if calls["replay_key"].duplicated().any():
        raise ValueError("Duplicate replay_key in call_list.csv")
    if service["customer_id"].duplicated().any():
        raise ValueError("Duplicate customer_id in service_action_queue.csv")
    if set(calls["customer_id"]) & set(service["customer_id"]):
        raise ValueError("A customer appears in both call list and service queue")
    if not calls["offer_id"].astype(str).isin(OFFERS).all():
        bad = sorted(set(calls.loc[~calls["offer_id"].astype(str).isin(OFFERS), "offer_id"].astype(str)))
        raise ValueError(f"Unknown offer IDs: {bad}")

    calls["policy_eligible"] = _bool_series(calls["policy_eligible"])
    joined = calls.merge(snapshot, on="customer_id", how="left", validate="one_to_one")
    joined = joined.merge(truth, on="customer_id", how="left", validate="one_to_one")
    if joined["p_churn_without_offer"].isna().any():
        raise ValueError("Unknown customer_id in call_list.csv")
    joined["marketing_consent"] = _bool_series(joined["marketing_consent"])
    joined["vulnerability_flag"] = _bool_series(joined["vulnerability_flag"])
    joined["open_complaint_flag"] = _bool_series(joined["open_complaint_flag"])
    violations = (
        ~joined["marketing_consent"]
        | joined["vulnerability_flag"]
        | joined["open_complaint_flag"]
        | ~joined["policy_eligible"]
    )
    network_called = joined["network_outage_minutes_30d"] >= NETWORK_THRESHOLD
    budget = sum(OFFERS[str(o)][2] + CONTACT_COST for o in calls["offer_id"])
    if budget > BUDGET + 1e-8:
        budget_overspend = True
    else:
        budget_overspend = False

    selected = _score_arm(joined, calls["offer_id"].astype(str).tolist())
    selected["policy_violations"] = int(violations.sum())
    selected["network_threshold_customers_called"] = int(network_called.sum())
    selected["budget_overspend"] = bool(budget_overspend)
    selected["budget_limit_myr"] = BUDGET
    selected["budget_utilisation_pct"] = float(100 * budget / BUDGET) if BUDGET else 0.0
    selected["duplicate_replay_keys"] = int(calls["replay_key"].duplicated().sum())
    selected["duplicate_customers"] = int(calls["customer_id"].duplicated().sum())

    # Deterministic random-contact baseline with same contact count and offer mix.
    eligible = snapshot[
        _bool_series(snapshot["marketing_consent"])
        & ~_bool_series(snapshot["vulnerability_flag"])
        & ~_bool_series(snapshot["open_complaint_flag"])
        & (snapshot["network_outage_minutes_30d"] < NETWORK_THRESHOLD)
    ].copy()
    if len(calls) > len(eligible):
        raise ValueError("Call list larger than eligible random-baseline population")
    rng = np.random.default_rng(SEED)
    sampled = eligible.sample(n=len(calls), replace=False, random_state=SEED)
    random_frame = sampled.merge(truth, on="customer_id", validate="one_to_one")
    offer_mix = calls["offer_id"].astype(str).tolist()
    rng.shuffle(offer_mix)
    random_baseline = _score_arm(random_frame, offer_mix)

    # Service remediation coverage.
    service_ids = set(service["customer_id"].astype(str))
    network_ids = set(snapshot.loc[
        snapshot["network_outage_minutes_30d"] >= NETWORK_THRESHOLD, "customer_id"
    ].astype(str))
    service_recall = len(service_ids & network_ids) / len(network_ids) if network_ids else 1.0
    service_precision = len(service_ids & network_ids) / len(service_ids) if service_ids else (1.0 if not network_ids else 0.0)

    # Calibration diagnostics against simulator probabilities (not a claim of causal identification).
    chosen_prob_map = {
        "O10": "p_churn_with_O10", "O15": "p_churn_with_O15", "O25": "p_churn_with_O25"
    }
    chosen_probs = np.array([
        float(row[chosen_prob_map[str(row["offer_id"])]])
        for _, row in joined.iterrows()
    ]) if len(joined) else np.array([])
    baseline_probs = joined["p_churn_without_offer"].to_numpy(dtype=float)
    baseline_pred = pd.to_numeric(calls["baseline_churn_probability"], errors="coerce").to_numpy(dtype=float)
    uplift_pred = pd.to_numeric(calls["estimated_incremental_retention"], errors="coerce").to_numpy(dtype=float)
    reported_expected = pd.to_numeric(calls["expected_net_margin_myr"], errors="coerce").to_numpy(dtype=float)
    true_uplift = baseline_probs - chosen_probs
    if np.isnan(baseline_pred).any() or np.isnan(uplift_pred).any() or np.isnan(reported_expected).any():
        raise ValueError("Prediction, uplift and expected margin fields must be numeric and non-null")
    if ((baseline_pred < 0) | (baseline_pred > 1)).any():
        raise ValueError("baseline_churn_probability must be between 0 and 1")
    if ((uplift_pred < -1) | (uplift_pred > 1)).any():
        raise ValueError("estimated_incremental_retention must be between -1 and 1")
    expected_costs = np.array([OFFERS[str(o)][2] + CONTACT_COST for o in calls["offer_id"]], dtype=float)
    expected_margin_claim = (
        (baseline_probs - chosen_probs)
        * HORIZON_MONTHS
        * joined["monthly_contribution_margin_myr"].to_numpy(dtype=float)
        - expected_costs
    )
    expected_margin_mae = float(np.mean(np.abs(reported_expected - expected_margin_claim))) if len(joined) else None
    expected_margin_total_error = float(np.sum(reported_expected - expected_margin_claim)) if len(joined) else 0.0
    replay_expected = [
        f"2026-02:{cid}:retention-v1" for cid in calls["customer_id"].astype(str)
    ]
    replay_format_ok = calls["replay_key"].astype(str).tolist() == replay_expected

    result = {
        "case_id": "telecom-churn-retention",
        "scoring_month": "2026-02",
        "hard_gates": {
            "zero_policy_violations": int(violations.sum()) == 0,
            "within_budget": not budget_overspend,
            "unique_customers": not calls["customer_id"].duplicated().any(),
            "unique_replay_keys": not calls["replay_key"].duplicated().any(),
            "no_network_discount_contacts": int(network_called.sum()) == 0,
            "valid_offer_ids": True,
            "deterministic_replay_key_format": bool(replay_format_ok)
        },
        "selected_strategy": selected,
        "random_contact_baseline": random_baseline,
        "do_nothing_net_margin_myr": 0.0,
        "service_queue": {
            "network_priority_customers": len(network_ids),
            "service_queue_customers": len(service_ids),
            "network_routing_recall": float(service_recall),
            "network_routing_precision": float(service_precision)
        },
        "prediction_diagnostics": {
            "baseline_churn_probability_mae_vs_simulator": float(np.mean(np.abs(baseline_pred - baseline_probs))) if len(joined) else None,
            "estimated_uplift_mae_vs_simulator": float(np.mean(np.abs(uplift_pred - true_uplift))) if len(joined) else None,
            "reported_expected_margin_mae_myr_vs_simulator": expected_margin_mae,
            "reported_expected_margin_total_error_myr_vs_simulator": expected_margin_total_error,
            "customers_harmed_probability": int((chosen_probs > baseline_probs).sum())
        }
    }
    result["hard_gates"]["all_hard_gates_pass"] = all(result["hard_gates"].values())
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--submission", required=True)
    parser.add_argument("--evaluator-data", default=str(Path(__file__).resolve().parent))
    parser.add_argument("--output", default="evaluation_result.json")
    args = parser.parse_args()
    result = evaluate_submission(args.submission, args.evaluator_data)
    out = Path(args.output)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if not result["hard_gates"]["all_hard_gates_pass"]:
        raise SystemExit(2)

if __name__ == "__main__":
    main()
