"""SQLite persistence seeded from examples/customer-master-data-quality/data/*.csv."""
from __future__ import annotations

import csv
import os
import sqlite3
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def db_path() -> Path:
    return Path(os.environ.get("CMDQ_DB", Path(__file__).resolve().parent / "cmdq.db"))


def _read_csv(name: str) -> list[dict[str, str]]:
    path = DATA_DIR / name
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


DDL = """
CREATE TABLE IF NOT EXISTS source_record (
  source_record_id TEXT PRIMARY KEY,
  source_system TEXT NOT NULL,
  source_customer_id TEXT,
  customer_name TEXT,
  trading_name TEXT,
  website_domain TEXT,
  contact_email TEXT,
  phone TEXT,
  address_line_1 TEXT,
  city TEXT,
  postcode TEXT,
  country TEXT,
  tax_identifier TEXT,
  annual_value_usd TEXT,
  account_status TEXT,
  record_owner TEXT,
  created_at TEXT,
  updated_at TEXT,
  source_notes TEXT
);
CREATE TABLE IF NOT EXISTS candidate_pair (
  pair_id TEXT PRIMARY KEY,
  record_a_id TEXT NOT NULL,
  record_b_id TEXT NOT NULL,
  candidate_reason TEXT
);
CREATE TABLE IF NOT EXISTS change_request (
  change_request_id TEXT PRIMARY KEY,
  source_record_id TEXT NOT NULL,
  requested_field TEXT NOT NULL,
  current_value TEXT,
  proposed_value TEXT,
  evidence_type TEXT,
  evidence_reference TEXT,
  request_channel TEXT,
  requested_at TEXT
);
CREATE TABLE IF NOT EXISTS field_source_rule (
  field_name TEXT PRIMARY KEY,
  preferred_source TEXT,
  fallback_source TEXT,
  rule TEXT
);
CREATE TABLE IF NOT EXISTS pair_decision (
  pair_id TEXT PRIMARY KEY,
  name_jaccard REAL,
  domain_match INTEGER,
  tax_id_match INTEGER,
  country_match INTEGER,
  postcode_match INTEGER,
  merge_score REAL,
  veto_flags TEXT,
  recommendation TEXT,
  idempotency_key TEXT UNIQUE,
  decided_at TEXT
);
CREATE TABLE IF NOT EXISTS change_decision (
  change_request_id TEXT PRIMARY KEY,
  requested_field TEXT,
  current_value TEXT,
  proposed_value TEXT,
  preferred_source TEXT,
  evidence_reference TEXT,
  disposition TEXT,
  rationale TEXT,
  idempotency_key TEXT UNIQUE,
  decided_at TEXT
);
CREATE TABLE IF NOT EXISTS approval (
  change_request_id TEXT PRIMARY KEY,
  approver TEXT,
  approved_at TEXT
);
CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  subject_kind TEXT,
  subject_id TEXT,
  decision TEXT,
  detail TEXT,
  created_at TEXT
);
"""


def _seed(conn: sqlite3.Connection) -> None:
    for row in _read_csv("source_records.csv"):
        conn.execute(
            """INSERT OR REPLACE INTO source_record VALUES (
               :source_record_id,:source_system,:source_customer_id,:customer_name,
               :trading_name,:website_domain,:contact_email,:phone,:address_line_1,
               :city,:postcode,:country,:tax_identifier,:annual_value_usd,
               :account_status,:record_owner,:created_at,:updated_at,:source_notes)""",
            row,
        )
    for row in _read_csv("candidate_pairs.csv"):
        conn.execute(
            """INSERT OR REPLACE INTO candidate_pair VALUES (
               :pair_id,:record_a_id,:record_b_id,:candidate_reason)""",
            row,
        )
    for row in _read_csv("change_requests.csv"):
        conn.execute(
            """INSERT OR REPLACE INTO change_request VALUES (
               :change_request_id,:source_record_id,:requested_field,:current_value,
               :proposed_value,:evidence_type,:evidence_reference,:request_channel,
               :requested_at)""",
            row,
        )
    for row in _read_csv("field_source_rules.csv"):
        conn.execute(
            """INSERT OR REPLACE INTO field_source_rule VALUES (
               :field_name,:preferred_source,:fallback_source,:rule)""",
            row,
        )


def init_db(reset: bool = False) -> None:
    if reset:
        try:
            db_path().unlink(missing_ok=True)
        except PermissionError:
            pass
    conn = connect()
    try:
        exists = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='source_record'"
        ).fetchone()
        if exists and not reset:
            return
        conn.executescript(DDL)
        _seed(conn)
        conn.commit()
    finally:
        conn.close()


def all_source_records() -> dict[str, dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM source_record").fetchall()
    return {r["source_record_id"]: dict(r) for r in rows}


def all_candidate_pairs() -> list[dict[str, Any]]:
    with connect() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM candidate_pair ORDER BY pair_id").fetchall()]


def all_change_requests() -> list[dict[str, Any]]:
    with connect() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM change_request ORDER BY change_request_id").fetchall()]


def field_rules() -> dict[str, dict[str, str]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM field_source_rule").fetchall()
    return {r["field_name"]: dict(r) for r in rows}


def upsert_pair_decision(d: dict[str, Any]) -> bool:
    """Returns True if the row is new."""
    with connect() as conn:
        existing = conn.execute(
            "SELECT 1 FROM pair_decision WHERE idempotency_key = ?",
            (d["idempotency_key"],),
        ).fetchone()
        if existing:
            return False
        conn.execute(
            """INSERT OR REPLACE INTO pair_decision VALUES (
               :pair_id,:name_jaccard,:domain_match,:tax_id_match,
               :country_match,:postcode_match,:merge_score,:veto_flags,
               :recommendation,:idempotency_key,:decided_at)""",
            d,
        )
        conn.commit()
        return True


def upsert_change_decision(d: dict[str, Any]) -> bool:
    with connect() as conn:
        existing = conn.execute(
            "SELECT 1 FROM change_decision WHERE idempotency_key = ?",
            (d["idempotency_key"],),
        ).fetchone()
        if existing:
            return False
        conn.execute(
            """INSERT OR REPLACE INTO change_decision VALUES (
               :change_request_id,:requested_field,:current_value,:proposed_value,
               :preferred_source,:evidence_reference,:disposition,:rationale,
               :idempotency_key,:decided_at)""",
            d,
        )
        conn.commit()
        return True


def audit(subject_kind: str, subject_id: str, decision: str, detail: str,
          now_iso: str) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO audit_log (subject_kind, subject_id, decision, detail, created_at)"
            " VALUES (?,?,?,?,?)",
            (subject_kind, subject_id, decision, detail, now_iso),
        )
        conn.commit()


def record_approval(change_request_id: str, approver: str, when_iso: str) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO approval VALUES (?,?,?)",
            (change_request_id, approver, when_iso),
        )
        conn.commit()


def list_pair_decisions() -> list[dict[str, Any]]:
    with connect() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM pair_decision ORDER BY pair_id").fetchall()]


def list_change_decisions() -> list[dict[str, Any]]:
    with connect() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM change_decision ORDER BY change_request_id").fetchall()]


def list_approvals() -> list[dict[str, Any]]:
    with connect() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT * FROM approval ORDER BY change_request_id").fetchall()]


def audit_count() -> int:
    with connect() as conn:
        return conn.execute("SELECT COUNT(*) AS n FROM audit_log").fetchone()["n"]


if __name__ == "__main__":
    init_db(reset=True)
    print("CMDQ_DB_OK records=", len(all_source_records()),
          "pairs=", len(all_candidate_pairs()),
          "changes=", len(all_change_requests()))
