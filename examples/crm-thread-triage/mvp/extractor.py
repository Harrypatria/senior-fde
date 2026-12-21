"""Deterministic root-request extractor (SYS-01) + record-type mapper (SYS-02).

Pure stdlib. No external model calls. Reads the full thread, splits it into
reply blocks, weights the newest unquoted block more heavily than quoted
history, and matches the 25-entry jargon map plus a fixed keyword table.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Known intent labels aligned with data/threads.csv known_root_intent column.
INTENT_KEYWORDS: dict[str, tuple[str, ...]] = {
    "sev1_incident": ("sev-1", "sev 1", "sev1", "p0", "login failure", "cannot log in", "cannot login"),
    "sev2_performance": ("sev-2", "sev 2", "sev2", "p1", "slow", "latency spike", "performance regression", "timeouts"),
    "churn_risk": ("churn", "cancel", "not renew", "nps-red", "leaving the platform", "evaluating alternatives"),
    "billing_dispute_and_churn": ("disputed invoice", "billing dispute", "wrong charge", "overcharged"),
    "renewal_and_qbr": ("qbr", "quarterly business review", "renewal date", "renewal in"),
    "renewal_negotiation": ("renewal terms", "renewal negotiation", "pricing for renewal", "discount on renewal"),
    "expansion_proposal": ("expansion", "add more seats", "more licenses", "additional users", "grow our usage"),
    "license_increase": ("license increase", "need more seats", "upgrade our plan", "bump our seat count"),
    "seasonal_license_pool": ("seasonal license", "temporary seats", "short-term pool", "flex seats"),
    "sso_request": ("sso", "single sign-on", "single sign on", "okta integration", "saml"),
    "mfa_enablement": ("mfa", "multi-factor", "multi factor", "two factor", "2fa"),
    "audit_log_export": ("audit log", "export logs", "log export", "access log export"),
    "audit_access_request": ("audit access", "compliance audit", "auditor access", "regulatory audit", "soc 2 audit"),
    "data_residency": ("data residency", "eu region", "data stays in", "in-region storage"),
    "rate_limit_request": ("rate limit", "api limit", "throttling", "429", "quota increase"),
    "onboarding_blocker": ("onboarding is blocked", "onboarding is stuck", "onboarding stuck", "onboarding blocked", "blocked on setup", "stuck in onboarding", "past the original go-live", "go-live date"),
    "password_reset_issue": ("password reset", "reset my password", "forgot password"),
    "case_consolidation_and_mfa": ("consolidate case", "consolidate them", "merge case", "duplicate case", "three open cases", "multi-thread confusion", "open cases about the same"),
    "multi_intent_rate_limit_and_mfa": ("rate limit and mfa", "rate limit + mfa"),
    "feature_request_reporting": ("feature request", "would be great if", "wish list", "custom report"),
    "offline_mode_question": ("offline mode", "work offline", "without internet"),
    "invoice_resend": ("resend the invoice", "resend the october invoice", "resend the", "send the invoice again", "copy of invoice", "resend", "went to an old address"),
    "invoice_address_change": ("invoice address", "billing address", "change billing address"),
    "training_materials": ("training materials", "training docs", "training slides", "training session", "end-user training", "onboarding docs", "updated training", "training materials request"),
    "billing_contact_change": ("billing contact", "update billing contact", "new billing contact"),
}

RECORD_TYPE: dict[str, str] = {
    "sev1_incident": "Case",
    "sev2_performance": "Case",
    "churn_risk": "Case",
    "billing_dispute_and_churn": "Case",
    "sso_request": "Case",
    "mfa_enablement": "Case",
    "audit_log_export": "Case",
    "audit_access_request": "Case",
    "data_residency": "Case",
    "rate_limit_request": "Case",
    "onboarding_blocker": "Case",
    "password_reset_issue": "Case",
    "case_consolidation_and_mfa": "Case",
    "multi_intent_rate_limit_and_mfa": "Case",
    "feature_request_reporting": "Case",
    "offline_mode_question": "Case",
    "renewal_and_qbr": "Opportunity",
    "renewal_negotiation": "Opportunity",
    "expansion_proposal": "Opportunity",
    "license_increase": "Opportunity",
    "seasonal_license_pool": "Opportunity",
    "invoice_resend": "Task",
    "invoice_address_change": "Task",
    "training_materials": "Task",
    "billing_contact_change": "Task",
}

URGENCY_BY_INTENT: dict[str, str] = {
    "sev1_incident": "critical",
    "audit_access_request": "critical",
    "sev2_performance": "high",
    "churn_risk": "high",
    "billing_dispute_and_churn": "high",
    "sso_request": "high",
    "audit_log_export": "high",
    "data_residency": "high",
    "onboarding_blocker": "high",
    "expansion_proposal": "high",
    "renewal_negotiation": "high",
    "case_consolidation_and_mfa": "high",
    "multi_intent_rate_limit_and_mfa": "high",
    "mfa_enablement": "medium",
    "rate_limit_request": "medium",
    "password_reset_issue": "medium",
    "renewal_and_qbr": "medium",
    "license_increase": "medium",
    "seasonal_license_pool": "medium",
    "billing_contact_change": "medium",
    "invoice_resend": "low",
    "invoice_address_change": "low",
    "training_materials": "low",
    "offline_mode_question": "low",
    "feature_request_reporting": "low",
}


def load_jargon_map() -> dict[str, str]:
    path = DATA_DIR / "jargon_map.csv"
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as f:
        return {row["term"].strip().lower(): row["meaning"] for row in csv.DictReader(f)}


JARGON = load_jargon_map()

_REPLY_BOUNDARY = re.compile(
    r"(?:^|\n)(?:On\s.+?\swrote:|-{5,}\s*Forwarded message\s*-{5,}|From:\s+.+?@.+)",
    re.IGNORECASE,
)


def _split_blocks(body: str) -> list[tuple[str, float]]:
    """Return list of (block_text, weight). The first block (newest, unquoted)
    gets weight 2.0; subsequent blocks and any quoted history (lines starting
    with >) 0.5.
    """
    if not body:
        return []
    parts = _REPLY_BOUNDARY.split(body)
    parts = [p.strip() for p in parts if p and p.strip()]
    out: list[tuple[str, float]] = []
    for idx, part in enumerate(parts):
        unquoted = "\n".join(
            line for line in part.splitlines() if not line.lstrip().startswith(">")
        ).strip()
        quoted = "\n".join(
            line.lstrip("> ").strip() for line in part.splitlines() if line.lstrip().startswith(">")
        ).strip()
        if unquoted:
            out.append((unquoted, 2.0 if idx == 0 else 1.0))
        if quoted:
            out.append((quoted, 0.5))
    return out


def extract(raw_body: str, subject: str = "") -> dict[str, str | int]:
    """Return {extracted_request, urgency, record_type, score}.

    Deterministic: same (raw_body, subject) always yield the same answer.
    """
    full = f"{subject}\n{raw_body}" if subject else raw_body
    blocks = _split_blocks(full) or [(full, 1.0)]

    scores: dict[str, float] = {k: 0.0 for k in INTENT_KEYWORDS}
    for text, weight in blocks:
        lower = text.lower()
        for intent, keywords in INTENT_KEYWORDS.items():
            for kw in keywords:
                if kw in lower:
                    scores[intent] += weight * (2.0 if len(kw) > 8 else 1.0)
        # Jargon hits reinforce intent families.
        for term in JARGON:
            if term and term in lower:
                if term in ("csat drop", "nps-red", "churn"):
                    scores["churn_risk"] += weight * 0.5
                elif term in ("sev-1", "p0"):
                    scores["sev1_incident"] += weight * 1.5
                elif term in ("sev-2", "p1"):
                    scores["sev2_performance"] += weight * 1.0
                elif term == "qbr":
                    scores["renewal_and_qbr"] += weight * 1.0
                elif term == "sso":
                    scores["sso_request"] += weight * 1.5
                elif term == "mfa":
                    scores["mfa_enablement"] += weight * 1.0

    # Combined-intent override: both rate limit and MFA in top block -> multi-intent.
    if blocks:
        top_lower = blocks[0][0].lower()
        if ("rate limit" in top_lower or "429" in top_lower) and ("mfa" in top_lower or "multi-factor" in top_lower):
            scores["multi_intent_rate_limit_and_mfa"] += 6.0
        if ("consolidate" in top_lower or "three open cases" in top_lower or "multi-thread" in top_lower) and ("mfa" in top_lower or "multi-factor" in top_lower):
            scores["case_consolidation_and_mfa"] += 8.0
        if "billing" in top_lower and ("dispute" in top_lower or "wrong charge" in top_lower) and "churn" in top_lower:
            scores["billing_dispute_and_churn"] += 4.0

    intent = max(scores.items(), key=lambda kv: (kv[1], -len(kv[0])))[0]
    if scores[intent] <= 0.0:
        intent = "feature_request_reporting"  # safe default for unclear threads
    return {
        "extracted_request": intent,
        "urgency": URGENCY_BY_INTENT.get(intent, "medium"),
        "record_type": RECORD_TYPE.get(intent, "Case"),
        "score": round(scores[intent], 2),
    }


def normalized_root_snippet(raw_body: str, subject: str = "") -> str:
    """Normalize to a stable snippet used in the idempotency key.

    Uses the top (newest, unquoted) 240 chars after whitespace collapse so that
    an exact replay produces an identical hash.
    """
    full = f"{subject}\n{raw_body}" if subject else raw_body
    blocks = _split_blocks(full)
    top = blocks[0][0] if blocks else full
    collapsed = re.sub(r"\s+", " ", top.strip().lower())
    return collapsed[:240]
