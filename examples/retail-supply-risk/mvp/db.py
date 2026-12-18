"""SQLite store seeded from data/*.csv."""
from __future__ import annotations

import csv
import os
import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(os.environ.get("RETAIL_FDE_DB", Path(__file__).resolve().parent / "retail_risk.db"))
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _read_csv(name: str) -> list[dict[str, str]]:
    path = DATA_DIR / name
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(reset: bool = True) -> None:
    if reset and DB_PATH.exists():
        try:
            DB_PATH.unlink()
        except PermissionError:
            # Windows holds the file while a prior uvicorn child is alive;
            # fall through and reuse the existing schema instead of crashing.
            reset = False
    # Short-circuit when the schema is already there and we are not resetting.
    if not reset and DB_PATH.exists():
        with connect() as conn:
            exists = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='node_sku'"
            ).fetchone()
        if exists:
            return
    nodes = _read_csv("nodes.csv")
    history = _read_csv("lead_time_history.csv")
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE node_sku (
                node_id TEXT, sku TEXT, node_type TEXT, sku_name TEXT,
                on_hand REAL, velocity_per_day REAL, promo_uplift REAL,
                promo_cover_days INTEGER, supplier_lane TEXT,
                PRIMARY KEY (node_id, sku)
            );
            CREATE TABLE lead_time_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_lane TEXT, lead_days REAL, event_observed INTEGER
            );
            CREATE TABLE transfer_order (
                id TEXT PRIMARY KEY, sku TEXT, node_id TEXT,
                idempotency_key TEXT UNIQUE, status TEXT, attempts INTEGER DEFAULT 0
            );
            CREATE TABLE audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                decision TEXT, detail TEXT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        conn.executemany(
            """INSERT INTO node_sku VALUES (?,?,?,?,?,?,?,?,?)""",
            [
                (
                    r["node_id"], r["sku"], r["node_type"], r["sku_name"],
                    float(r["on_hand"]), float(r["velocity_per_day"]),
                    float(r["promo_uplift"]), int(r["promo_cover_days"]),
                    r["supplier_lane"],
                )
                for r in nodes
            ],
        )
        conn.executemany(
            """INSERT INTO lead_time_history (supplier_lane, lead_days, event_observed) VALUES (?,?,?)""",
            [(r["supplier_lane"], float(r["lead_days"]), int(r["event_observed"])) for r in history],
        )
        conn.commit()


def list_nodes() -> list[dict[str, Any]]:
    with connect() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM node_sku ORDER BY node_id, sku")]


def lead_history(lane: str) -> list[tuple[float, int]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT lead_days, event_observed FROM lead_time_history WHERE supplier_lane=?",
            (lane,),
        ).fetchall()
    return [(float(r["lead_days"]), int(r["event_observed"])) for r in rows]


def has_open_transfer(sku: str, node_id: str) -> bool:
    with connect() as conn:
        row = conn.execute(
            "SELECT 1 FROM transfer_order WHERE sku=? AND node_id=? AND status IN ('QUEUED','DISPATCHED') LIMIT 1",
            (sku, node_id),
        ).fetchone()
    return row is not None


def insert_transfer(tid: str, sku: str, node_id: str, idem: str) -> bool:
    try:
        with connect() as conn:
            conn.execute(
                "INSERT INTO transfer_order (id, sku, node_id, idempotency_key, status, attempts) VALUES (?,?,?,?, 'QUEUED', 0)",
                (tid, sku, node_id, idem),
            )
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def list_queued_transfers(limit: int = 50) -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, sku, node_id, idempotency_key, status, attempts FROM transfer_order "
            "WHERE status='QUEUED' ORDER BY rowid LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(r) for r in rows]


def mark_transfer(tid: str, status: str, attempts: int) -> None:
    with connect() as conn:
        conn.execute(
            "UPDATE transfer_order SET status=?, attempts=? WHERE id=?",
            (status, attempts, tid),
        )
        conn.commit()


def log_audit(decision: str, detail: str) -> None:
    with connect() as conn:
        conn.execute("INSERT INTO audit_log (decision, detail) VALUES (?,?)", (decision, detail))
        conn.commit()


if __name__ == "__main__":
    init_db()
    print("RETAIL_DB_OK", len(list_nodes()))
