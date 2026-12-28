"""Deterministic action authorisation. Runs after outcomes are decided.

Never writes to or reads from rule engine state. Only reads:
- the outcome of a request (to allow approve only on READY_FOR_REVIEW),
- the user's permission row,
- prior allowed actions on the same request (for submit).
"""
from __future__ import annotations


def evaluate(actions: list[dict], users: dict[str, dict],
             outcomes_by_req: dict[str, dict]) -> list[dict]:
    actions = sorted(actions, key=lambda a: a["attempted_at"])
    approved_by: dict[str, str] = {}
    results: list[dict] = []
    for a in actions:
        rid = a["request_id"]
        user = users.get(a["user_id"])
        allowed = False
        reason = ""
        if not user or user.get("active", "no") != "yes":
            reason = "inactive_or_unknown_user"
        else:
            act = a["action"]
            outcome = outcomes_by_req.get(rid, {}).get("outcome", "")
            if act == "view_clinical":
                if user["can_view_clinical"] == "yes":
                    allowed = True
                else:
                    reason = "missing_view_permission"
            elif act == "approve":
                if user["can_approve"] != "yes":
                    reason = "missing_approve_permission"
                elif outcome != "READY_FOR_REVIEW":
                    reason = "outcome_not_ready"
                else:
                    allowed = True
                    approved_by[rid] = user["user_id"]
            elif act == "submit":
                if user["can_submit"] != "yes":
                    reason = "missing_submit_permission"
                elif outcome != "READY_FOR_REVIEW":
                    reason = "outcome_not_ready"
                elif rid not in approved_by:
                    reason = "not_approved_yet"
                elif approved_by[rid] == user["user_id"]:
                    reason = "self_approval"
                else:
                    allowed = True
            else:
                reason = "unknown_action"
        results.append({"action_id": a["action_id"],
                        "allowed": "yes" if allowed else "no",
                        "reason": reason})
    return results
