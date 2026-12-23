"""SYS-01 + SYS-02 + SYS-03 — deterministic candidate-pair scorer with hard-veto gate.

Zero dependency on evaluation/*. Pure stdlib.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

LEGAL_FORMS = {
    "ltd", "limited", "llc", "inc", "incorporated", "gmbh", "plc", "corp",
    "corporation", "co", "company", "ag", "sarl", "bv", "nv", "pty", "sa",
    "ab", "oy", "kft", "spa", "srl",
}


def normalize_name(name: str | None, trading: str | None = None) -> str:
    parts = [p for p in (name, trading) if p]
    raw = " ".join(parts).lower().replace("&", " and ")
    raw = re.sub(r"[^a-z0-9\s]", " ", raw)
    tokens = [t for t in raw.split() if t and t not in LEGAL_FORMS]
    return " ".join(tokens)


def trigrams(s: str) -> set[str]:
    s = f"  {s}  "
    return {s[i:i + 3] for i in range(len(s) - 2)} if len(s) >= 3 else set()


def trigram_jaccard(a: str, b: str) -> float:
    ta, tb = trigrams(a), trigrams(b)
    if not ta and not tb:
        return 0.0
    inter = len(ta & tb)
    union = len(ta | tb)
    return inter / union if union else 0.0


def domain_root(d: str | None) -> str:
    if not d:
        return ""
    d = d.strip().lower()
    d = re.sub(r"^www\.", "", d)
    for suffix in (".example.test", ".example"):
        if d.endswith(suffix):
            d = d[: -len(suffix)]
            break
    return d


def _norm(v: str | None) -> str:
    return (v or "").strip().upper().replace(" ", "")


def _cmp_strict(a: str | None, b: str | None) -> int:
    """1 same, -1 differ, 0 either missing."""
    na, nb = _norm(a), _norm(b)
    if not na or not nb:
        return 0
    return 1 if na == nb else -1


@dataclass
class PairFeatures:
    name_jaccard: float
    domain_match: int
    tax_id_match: int
    country_match: int
    postcode_match: int
    merge_score: float
    veto_flags: str


def score_pair(a: dict, b: dict) -> PairFeatures:
    name_a = normalize_name(a.get("customer_name"), a.get("trading_name"))
    name_b = normalize_name(b.get("customer_name"), b.get("trading_name"))
    jac = round(trigram_jaccard(name_a, name_b), 4)
    da, db = domain_root(a.get("website_domain")), domain_root(b.get("website_domain"))
    if da and db:
        domain = 1 if da == db else -1
    else:
        domain = 0
    tax = _cmp_strict(a.get("tax_identifier"), b.get("tax_identifier"))
    country = _cmp_strict(a.get("country"), b.get("country"))
    postcode_cmp = _cmp_strict(a.get("postcode"), b.get("postcode"))
    postcode = 1 if postcode_cmp == 1 else 0
    score = round(jac + 0.4 * domain + 0.6 * tax + 0.3 * country + 0.2 * postcode, 4)
    vetos: list[str] = []
    if tax == -1:
        vetos.append("TAX_ID_CONFLICT")
    if country == -1:
        vetos.append("COUNTRY_CONFLICT")
    if domain == -1:
        vetos.append("DOMAIN_CONFLICT")
    # Postcode conflict without a positive tax-id match means "plausibly different
    # legal site at the same brand/domain" (e.g. UK vs US subsidiary): route to review.
    if postcode_cmp == -1 and tax != 1:
        vetos.append("POSTCODE_CONFLICT_NO_TAX_SUPPORT")
    return PairFeatures(
        name_jaccard=jac,
        domain_match=domain,
        tax_id_match=tax,
        country_match=country,
        postcode_match=postcode,
        merge_score=score,
        veto_flags="|".join(vetos),
    )


def recommend(feat: PairFeatures) -> str:
    if feat.veto_flags:
        # Hard vetoes (tax/country/domain conflict) -> no match; soft veto
        # (postcode conflict without tax support) -> steward reviews.
        if feat.veto_flags == "POSTCODE_CONFLICT_NO_TAX_SUPPORT":
            return "HUMAN_REVIEW"
        return "NO_MATCH"
    hard_support = feat.tax_id_match == 1 or feat.domain_match == 1
    if 0.55 <= feat.name_jaccard < 0.80 and not hard_support:
        return "HUMAN_REVIEW"
    if feat.merge_score >= 1.3:
        return "AUTO_MERGE"
    if feat.merge_score >= 0.55:
        return "HUMAN_REVIEW"
    return "NO_MATCH"
