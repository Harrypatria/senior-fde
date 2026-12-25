"""SQLite schema and loaders for the Invoice ERP Posting MVP."""
from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

SCHEMA = """
CREATE TABLE IF NOT EXISTS suppliers (
  supplier_id TEXT PRIMARY KEY,
  legal_name TEXT, common_name TEXT,
  default_currency TEXT, country TEXT
);
CREATE TABLE IF NOT EXISTS purchase_orders (
  po_number TEXT PRIMARY KEY,
  supplier_id TEXT, status TEXT,
  currency TEXT, total_amount REAL
);
CREATE TABLE IF NOT EXISTS invoices (
  invoice_id TEXT PRIMARY KEY,
  supplier_id TEXT, invoice_number TEXT, invoice_date TEXT,
  po_number TEXT, currency TEXT,
  subtotal REAL, tax_amount REAL, stated_total REAL,
  layout_notes TEXT, known_confidence TEXT,
  needs_human_review TEXT, known_status TEXT
);
CREATE TABLE IF NOT EXISTS invoice_lines (
  invoice_id TEXT, line_no INTEGER,
  description TEXT, quantity REAL, unit_price REAL, line_amount REAL
);
CREATE TABLE IF NOT EXISTS extractions (
  invoice_id TEXT PRIMARY KEY,
  confidence TEXT,
  arith_ok INTEGER,
  po_match_status TEXT,
  needs_human_review INTEGER,
  decision_reason TEXT
);
CREATE TABLE IF NOT EXISTS erp_postings (
  posting_id INTEGER PRIMARY KEY AUTOINCREMENT,
  supplier_id TEXT NOT NULL,
  invoice_number TEXT NOT NULL,
  invoice_id TEXT NOT NULL,
  amount REAL NOT NULL,
  timestamp_iso TEXT NOT NULL,
  UNIQUE(supplier_id, invoice_number)
);
CREATE TABLE IF NOT EXISTS audit_log (
  audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
  invoice_id TEXT NOT NULL,
  invoice_number TEXT,
  supplier_id TEXT,
  stated_total REAL,
  po_match_status TEXT,
  confidence TEXT,
  approval_status TEXT,
  posting_status TEXT,
  decision_reason TEXT,
  timestamp_iso TEXT NOT NULL
);
"""


def connect(db_path: str | Path) -> sqlite3.Connection:
    con = sqlite3.connect(str(db_path))
    con.row_factory = sqlite3.Row
    con.executescript("PRAGMA journal_mode=WAL;")
    con.executescript(SCHEMA)
    return con


def _rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_csvs(con: sqlite3.Connection, data_dir: Path = DATA_DIR) -> dict[str, int]:
    counts: dict[str, int] = {}
    for tbl in ("suppliers", "purchase_orders", "invoices", "invoice_lines",
                "extractions", "erp_postings", "audit_log"):
        con.execute(f"DELETE FROM {tbl}")

    for row in _rows(data_dir / "suppliers.csv"):
        con.execute(
            "INSERT INTO suppliers VALUES (?,?,?,?,?)",
            (row["supplier_id"], row["legal_name"], row["common_name"],
             row["default_currency"], row["country"]),
        )
    counts["suppliers"] = con.execute("SELECT COUNT(*) FROM suppliers").fetchone()[0]

    for row in _rows(data_dir / "purchase_orders.csv"):
        con.execute(
            "INSERT INTO purchase_orders VALUES (?,?,?,?,?)",
            (row["po_number"], row["supplier_id"], row["status"],
             row["currency"], float(row["total_amount"])),
        )
    counts["purchase_orders"] = con.execute("SELECT COUNT(*) FROM purchase_orders").fetchone()[0]

    for row in _rows(data_dir / "invoices.csv"):
        con.execute(
            "INSERT INTO invoices VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (row["invoice_id"], row["supplier_id"], row["invoice_number"],
             row["invoice_date"], row.get("po_number") or None, row["currency"],
             float(row["subtotal"]), float(row["tax_amount"]), float(row["stated_total"]),
             row["layout_notes"], row["known_confidence"],
             row["needs_human_review"], row["known_status"]),
        )
    counts["invoices"] = con.execute("SELECT COUNT(*) FROM invoices").fetchone()[0]

    for row in _rows(data_dir / "invoice_lines.csv"):
        con.execute(
            "INSERT INTO invoice_lines VALUES (?,?,?,?,?,?)",
            (row["invoice_id"], int(row["line_no"]), row["description"],
             float(row["quantity"]), float(row["unit_price"]), float(row["line_amount"])),
        )
    counts["invoice_lines"] = con.execute("SELECT COUNT(*) FROM invoice_lines").fetchone()[0]

    con.commit()
    return counts


def all_invoices(con: sqlite3.Connection) -> list[dict]:
    return [dict(r) for r in con.execute("SELECT * FROM invoices").fetchall()]


def lines_for(con: sqlite3.Connection, invoice_id: str) -> list[dict]:
    return [dict(r) for r in con.execute(
        "SELECT * FROM invoice_lines WHERE invoice_id = ? ORDER BY line_no",
        (invoice_id,)).fetchall()]


def po_by_number(con: sqlite3.Connection, po_number: str | None) -> dict | None:
    if not po_number:
        return None
    r = con.execute("SELECT * FROM purchase_orders WHERE po_number = ?",
                    (po_number,)).fetchone()
    return dict(r) if r else None
