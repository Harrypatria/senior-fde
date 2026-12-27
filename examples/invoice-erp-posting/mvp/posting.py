"""SYS-05 idempotent ERP write + SYS-06 audit row."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone


def iso_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def try_post(con: sqlite3.Connection, invoice: dict) -> tuple[int, bool]:
    """Idempotent insert keyed on (supplier_id, invoice_number).

    Returns (posting_id, created). created=False means the second attempt
    hit the UNIQUE constraint and no new row was written.
    """
    row = con.execute(
        "SELECT posting_id FROM erp_postings WHERE supplier_id = ? AND invoice_number = ?",
        (invoice["supplier_id"], invoice["invoice_number"]),
    ).fetchone()
    if row is not None:
        return int(row[0]), False

    cur = con.execute(
        "INSERT OR IGNORE INTO erp_postings "
        "(supplier_id, invoice_number, invoice_id, amount_cents, timestamp_iso) "
        "VALUES (?, ?, ?, ?, ?)",
        (invoice["supplier_id"], invoice["invoice_number"], invoice["invoice_id"],
         int(invoice["stated_total_cents"]), iso_now()),
    )
    if cur.rowcount == 0:
        row = con.execute(
            "SELECT posting_id FROM erp_postings WHERE supplier_id = ? AND invoice_number = ?",
            (invoice["supplier_id"], invoice["invoice_number"]),
        ).fetchone()
        return int(row[0]), False
    return int(cur.lastrowid), True


def write_audit(
    con: sqlite3.Connection,
    invoice: dict,
    decision,
    approval_status: str,
    posting_status: str,
) -> None:
    con.execute(
        "INSERT INTO audit_log "
        "(invoice_id, invoice_number, supplier_id, stated_total_cents, po_match_status, "
        " confidence, approval_status, posting_status, decision_reason, timestamp_iso) "
        "VALUES (?,?,?,?,?,?,?,?,?,?)",
        (
            invoice["invoice_id"], invoice["invoice_number"], invoice["supplier_id"],
            int(invoice["stated_total_cents"]), decision.po_match_status,
            decision.confidence, approval_status, posting_status,
            decision.decision_reason, iso_now(),
        ),
    )
