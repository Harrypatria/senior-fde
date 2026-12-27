"""Core engine: SYS-01 extraction, SYS-02 arithmetic, SYS-03 PO match, SYS-04 router.

Shared by the FastAPI service, the Streamlit viewer and the verification harness
so all three produce identical numbers.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable

# Policy constants in integer cents, so every comparison is exact.
TOLERANCE_CENTS = 5                     # 0.05
HIGH_VALUE_THRESHOLD_CENTS = 1_000_000  # 10,000.00

# Display values derived from the constants above.
TOLERANCE = Decimal(TOLERANCE_CENTS) / 100
HIGH_VALUE_THRESHOLD = Decimal(HIGH_VALUE_THRESHOLD_CENTS) / 100


@dataclass
class Decision:
    invoice_id: str
    confidence: str          # high / medium / low
    arith_ok: bool
    po_match_status: str     # match_po / partial_po / no_po_found
    needs_human_review: bool
    decision_reason: str


def _confidence(invoice: dict) -> str:
    """SYS-01 confidence tier from layout_notes + completeness."""
    notes = (invoice.get("layout_notes") or "").lower()
    tax = int(invoice.get("tax_amount_cents") or 0)
    stated = int(invoice.get("stated_total_cents") or 0)

    if "low contrast" in notes or "handwritten" in notes:
        return "low"
    if tax == 0 and stated > 0 and "tax" not in notes:
        return "low"
    if "shifted" in notes or "multi-page" in notes or "scanned" in notes \
            or "table break" in notes or not invoice.get("po_number"):
        return "medium"
    return "high"


def _arith_ok(invoice: dict, lines: Iterable[dict]) -> bool:
    """SYS-02 arithmetic check within TOLERANCE."""
    total_lines = sum(int(l.get("line_amount_cents") or 0) for l in lines)
    stated = int(invoice.get("stated_total_cents") or 0)
    tax = int(invoice.get("tax_amount_cents") or 0)
    return abs(total_lines + tax - stated) <= TOLERANCE_CENTS


def _po_match(invoice: dict, po: dict | None) -> str:
    """SYS-03 PO match status."""
    if not invoice.get("po_number"):
        return "no_po_found"
    if po is None:
        return "no_po_found"
    delta = abs(int(po.get("total_amount_cents") or 0)
                - int(invoice.get("stated_total_cents") or 0))
    if delta <= TOLERANCE_CENTS:
        return "match_po"
    return "partial_po"


def decide(invoice: dict, lines: list[dict], po: dict | None) -> Decision:
    """Run SYS-01 .. SYS-04 for one invoice."""
    confidence = _confidence(invoice)
    arith_ok = _arith_ok(invoice, lines)
    po_match_status = _po_match(invoice, po)
    stated = int(invoice.get("stated_total_cents") or 0)

    reasons: list[str] = []
    if stated >= HIGH_VALUE_THRESHOLD_CENTS:
        reasons.append("high_value")
    if confidence == "low":
        reasons.append("low_confidence")
    if not arith_ok:
        reasons.append("amount_mismatch")
    if po_match_status == "no_po_found":
        reasons.append("no_po_found")
    needs_review = bool(reasons)
    if not needs_review:
        reasons.append("auto_ok")

    return Decision(
        invoice_id=invoice["invoice_id"],
        confidence=confidence,
        arith_ok=arith_ok,
        po_match_status=po_match_status,
        needs_human_review=needs_review,
        decision_reason=",".join(reasons),
    )
