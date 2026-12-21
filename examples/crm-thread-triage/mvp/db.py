"""SQLite persistence seeded from examples/crm-thread-triage/data/*.csv."""
from __future__ import annotations

import csv
import os
import sqlite3
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def db_path() -> Path:
    return Path(os.environ.get("CRM_FDE_DB", Path(__file__).resolve().parent / "crm_thread_triage.db"))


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


SCHEMA = """
CREATE TABLE IF NOT EXISTS account (
    account_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    annual_value_usd INTEGER NOT NULL,
    owner_email TEXT NOT NULL,
    segment TEXT NOT NULL,
    industry TEXT NOT NULL,
    region TEXT NOT NULL,
    renewal_month TEXT NOT NULL,
    health_flag TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS idempotency_record (
    idempotency_key TEXT PRIMARY KEY,
    thread_id TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS crm_record (
    id TEXT PRIMARY KEY,
    thread_id TEXT NOT NULL,
    account_id TEXT NOT NULL,
    record_type TEXT NOT NULL,
    owner_email TEXT NOT NULL,
    idempotency_key TEXT UNIQUE NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (account_id) REFERENCES account(account_id)
);
CREATE TABLE IF NOT EXISTS pending_approval (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thread_id TEXT NOT NULL,
    account_id TEXT NOT NULL,
    record_type TEXT NOT NULL,
    owner_email TEXT NOT NULL,
    idempotency_key TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (account_id) REFERENCES account(account_id)
);
CREATE TABLE IF NOT EXISTS decision_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thread_id TEXT NOT NULL,
    extracted_request TEXT NOT NULL,
    suggested_record_type TEXT NOT NULL,
    suggested_owner TEXT NOT NULL,
    approval_status TEXT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""


def _has_schema(conn: sqlite3.Connection) -> bool:
    row = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='account'"
    ).fetchone()
    return row is not None


def init_db(reset: bool = False) -> None:
    path = db_path()
    if reset and path.exists():
        try:
            path.unlink()
        except PermissionError:
            # Windows may hold the file; fall through and reuse.
            pass
    with connect() as conn:
        if _has_schema(conn) and not reset:
            return
        conn.executescript(SCHEMA)
        # On reset path, tables were just recreated; on fresh path they are empty.
        accounts = _read_csv("accounts.csv")
        conn.executemany(
            """
            INSERT OR REPLACE INTO account
            (account_id, name, annual_value_usd, owner_email, segment, industry, region, renewal_month, health_flag)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    r["account_id"],
                    r["name"],
                    int(r["annual_value_usd"]),
                    r["owner_email"],
                    r["segment"],
                    r["industry"],
                    r["region"],
                    r["renewal_month"],
                    r["health_flag"],
                )
                for r in accounts
            ],
        )
        conn.commit()


def reset_processing_state() -> None:
    """Clear idempotency, pending, crm records and decision log but keep accounts."""
    with connect() as conn:
        conn.executescript(
            """
            DELETE FROM idempotency_record;
            DELETE FROM crm_record;
            DELETE FROM pending_approval;
            DELETE FROM decision_log;
            """
        )
        conn.commit()


def get_account(account_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute("SELECT * FROM account WHERE account_id = ?", (account_id,)).fetchone()
    return dict(row) if row else None


def list_accounts() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM account ORDER BY account_id").fetchall()
    return [dict(r) for r in rows]


def idempotency_seen(key: str) -> bool:
    with connect() as conn:
        row = conn.execute(
            "SELECT 1 FROM idempotency_record WHERE idempotency_key = ?", (key,)
        ).fetchone()
    return row is not None


def record_idempotency(key: str, thread_id: str) -> bool:
    try:
        with connect() as conn:
            conn.execute(
                "INSERT INTO idempotency_record (idempotency_key, thread_id) VALUES (?, ?)",
                (key, thread_id),
            )
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def insert_crm_record(
    rec_id: str,
    thread_id: str,
    account_id: str,
    record_type: str,
    owner_email: str,
    idempotency_key: str,
) -> bool:
    try:
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO crm_record
                (id, thread_id, account_id, record_type, owner_email, idempotency_key)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (rec_id, thread_id, account_id, record_type, owner_email, idempotency_key),
            )
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def insert_pending_approval(
    thread_id: str,
    account_id: str,
    record_type: str,
    owner_email: str,
    idempotency_key: str,
) -> int:
    with connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO pending_approval
            (thread_id, account_id, record_type, owner_email, idempotency_key)
            VALUES (?, ?, ?, ?, ?)
            """,
            (thread_id, account_id, record_type, owner_email, idempotency_key),
        )
        conn.commit()
        return int(cur.lastrowid)


def pending_by_thread(thread_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM pending_approval WHERE thread_id = ? AND status = 'PENDING' ORDER BY id DESC LIMIT 1",
            (thread_id,),
        ).fetchone()
    return dict(row) if row else None


def mark_pending_status(pending_id: int, status: str) -> None:
    with connect() as conn:
        conn.execute(
            "UPDATE pending_approval SET status = ? WHERE id = ?", (status, pending_id)
        )
        conn.commit()


def list_pending() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM pending_approval WHERE status = 'PENDING' ORDER BY id"
        ).fetchall()
    return [dict(r) for r in rows]


def list_crm_records() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM crm_record ORDER BY created_at").fetchall()
    return [dict(r) for r in rows]


def write_decision_log(
    thread_id: str,
    extracted_request: str,
    suggested_record_type: str,
    suggested_owner: str,
    approval_status: str,
) -> None:
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO decision_log
            (thread_id, extracted_request, suggested_record_type, suggested_owner, approval_status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (thread_id, extracted_request, suggested_record_type, suggested_owner, approval_status),
        )
        conn.commit()


def list_decision_log(limit: int = 50) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM decision_log ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


def decision_log_count() -> int:
    with connect() as conn:
        return int(conn.execute("SELECT COUNT(*) AS n FROM decision_log").fetchone()["n"])


def decision_log_complete_count() -> int:
    """Rows where every OLA-5 field is non-empty."""
    with connect() as conn:
        rows = conn.execute("SELECT * FROM decision_log").fetchall()
    good = 0
    for r in rows:
        if all(
            (r[field] is not None and str(r[field]).strip())
            for field in (
                "thread_id",
                "extracted_request",
                "suggested_record_type",
                "suggested_owner",
                "approval_status",
                "created_at",
            )
        ):
            good += 1
    return good


if __name__ == "__main__":
    init_db(reset=True)
    print("CRM_DB_OK", "accounts=", len(list_accounts()), "data_dir=", DATA_DIR)
