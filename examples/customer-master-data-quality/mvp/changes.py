"""SYS-04 + SYS-05 — change-request router with sensitive-field approval gate."""
from __future__ import annotations

SENSITIVE_FIELDS = {"legal_name", "country", "tax_identifier", "annual_value_usd"}

# Evidence types that carry enough weight to be "strong"
STRONG_EVIDENCE = {
    "signed_order_form",
    "signed_contract",
    "company_registry",
    "verified_portal",
    "billing_portal",
}

WEAK_EVIDENCE = {"informal_email", "cleanup_batch", "unverified_note"}


def classify_change(row: dict, field_rules: dict[str, dict]) -> dict:
    field = row.get("requested_field", "")
    evidence_type = row.get("evidence_type", "")
    channel = row.get("request_channel", "")
    current = row.get("current_value", "")
    proposed = row.get("proposed_value", "")

    rule = field_rules.get(field, {})
    preferred = rule.get("preferred_source", "unspecified")
    fallback = rule.get("fallback_source", "unspecified")
    rule_text = rule.get("rule", "")

    # No delta: treat as insufficient_evidence (nothing to apply)
    no_delta = (current or "").strip() == (proposed or "").strip()

    is_sensitive = field in SENSITIVE_FIELDS
    strong = evidence_type in STRONG_EVIDENCE
    weak = evidence_type in WEAK_EVIDENCE

    if no_delta and not is_sensitive:
        disposition = "INSUFFICIENT_EVIDENCE"
    elif is_sensitive:
        disposition = "HOLD_FOR_APPROVAL"
    elif strong:
        disposition = "ELIGIBLE_FOR_CONTROLLED_UPDATE"
    elif weak:
        disposition = "INSUFFICIENT_EVIDENCE"
    else:
        disposition = "HUMAN_REVIEW"

    rationale = (
        f"field={field}; preferred_source={preferred}; fallback={fallback}; "
        f"evidence={evidence_type}; channel={channel}; rule={rule_text or 'n/a'}"
    )
    return {
        "disposition": disposition,
        "preferred_source": preferred,
        "rationale": rationale,
    }
