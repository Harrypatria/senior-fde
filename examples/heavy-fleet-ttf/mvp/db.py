"""SQLite persistence seeded from examples/heavy-fleet-ttf/data/*.csv."""
from __future__ import annotations

import csv
import os
import sqlite3
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def db_path() -> Path:
    return Path(os.environ.get("SENIOR_FDE_DB", Path(__file__).resolve().parent / "heavy_fleet_pdm.db"))


def _read_csv(name: str) -> list[dict[str, str]]:
    path = DATA_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Missing dataset: {path}")
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


def init_db(reset: bool = True) -> None:
    path = db_path()
    if reset and path.exists():
        path.unlink()
    assets = _read_csv("assets.csv")
    history = _read_csv("component_history.csv")
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS heavy_asset (
                asset_id TEXT PRIMARY KEY,
                sector TEXT NOT NULL,
                asset_name TEXT NOT NULL,
                engine_hours REAL NOT NULL,
                spare_part_code TEXT NOT NULL,
                spare_qty INTEGER NOT NULL,
                health_status TEXT NOT NULL DEFAULT 'HEALTHY_MONITORING'
            );
            CREATE TABLE IF NOT EXISTS component_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                regime TEXT NOT NULL,
                duration_hours REAL NOT NULL,
                event_observed INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS work_order (
                id TEXT PRIMARY KEY,
                asset_id TEXT NOT NULL,
                idempotency_key TEXT UNIQUE NOT NULL,
                priority TEXT NOT NULL,
                status TEXT NOT NULL,
                erp_wo_number TEXT,
                attempts INTEGER NOT NULL DEFAULT 0,
                FOREIGN KEY (asset_id) REFERENCES heavy_asset(asset_id)
            );
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_id TEXT,
                decision TEXT NOT NULL,
                detail TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            """
        )
        conn.executemany(
            """
            INSERT INTO heavy_asset
            (asset_id, sector, asset_name, engine_hours, spare_part_code, spare_qty)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    r["asset_id"],
                    r["sector"],
                    r["asset_name"],
                    float(r["engine_hours"]),
                    r["spare_part_code"],
                    int(r["spare_qty"]),
                )
                for r in assets
            ],
        )
        conn.executemany(
            """
            INSERT INTO component_history (regime, duration_hours, event_observed)
            VALUES (?, ?, ?)
            """,
            [
                (r["regime"], float(r["duration_hours"]), int(r["event_observed"]))
                for r in history
            ],
        )
        conn.commit()


def fetch_history(regime: str) -> list[tuple[float, int]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT duration_hours, event_observed FROM component_history WHERE regime = ?",
            (regime,),
        ).fetchall()
    return [(float(r["duration_hours"]), int(r["event_observed"])) for r in rows]


def get_asset(asset_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            "SELECT * FROM heavy_asset WHERE asset_id = ?", (asset_id,)
        ).fetchone()
    return dict(row) if row else None


def list_assets() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute("SELECT * FROM heavy_asset ORDER BY sector").fetchall()
    return [dict(r) for r in rows]


def update_asset_hours_status(
    asset_id: str, engine_hours: float, health_status: str
) -> None:
    with connect() as conn:
        conn.execute(
            """
            UPDATE heavy_asset
            SET engine_hours = ?, health_status = ?
            WHERE asset_id = ?
            """,
            (engine_hours, health_status, asset_id),
        )
        conn.commit()


def has_open_work_order(asset_id: str) -> bool:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT 1 FROM work_order
            WHERE asset_id = ? AND status IN ('QUEUED', 'DISPATCHED')
            LIMIT 1
            """,
            (asset_id,),
        ).fetchone()
    return row is not None


def insert_work_order(
    wo_id: str,
    asset_id: str,
    idempotency_key: str,
    priority: str,
    status: str = "QUEUED",
) -> bool:
    try:
        with connect() as conn:
            conn.execute(
                """
                INSERT INTO work_order
                (id, asset_id, idempotency_key, priority, status, attempts)
                VALUES (?, ?, ?, ?, ?, 0)
                """,
                (wo_id, asset_id, idempotency_key, priority, status),
            )
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def log_audit(asset_id: str | None, decision: str, detail: str) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT INTO audit_log (asset_id, decision, detail) VALUES (?, ?, ?)",
            (asset_id, decision, detail),
        )
        conn.commit()


def latest_work_order(asset_id: str) -> dict[str, Any] | None:
    with connect() as conn:
        row = conn.execute(
            """
            SELECT * FROM work_order
            WHERE asset_id = ?
            ORDER BY rowid DESC
            LIMIT 1
            """,
            (asset_id,),
        ).fetchone()
    return dict(row) if row else None


def queued_work_orders() -> list[dict[str, Any]]:
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM work_order WHERE status = 'QUEUED' ORDER BY id"
        ).fetchall()
    return [dict(r) for r in rows]


def mark_work_order(
    wo_id: str,
    status: str,
    erp_wo_number: str | None = None,
    attempts: int | None = None,
) -> None:
    with connect() as conn:
        if attempts is not None and erp_wo_number is not None:
            conn.execute(
                """
                UPDATE work_order
                SET status = ?, erp_wo_number = ?, attempts = ?
                WHERE id = ?
                """,
                (status, erp_wo_number, attempts, wo_id),
            )
        elif attempts is not None:
            conn.execute(
                "UPDATE work_order SET status = ?, attempts = ? WHERE id = ?",
                (status, attempts, wo_id),
            )
        else:
            conn.execute(
                "UPDATE work_order SET status = ?, erp_wo_number = ? WHERE id = ?",
                (status, erp_wo_number, wo_id),
            )
        conn.commit()


if __name__ == "__main__":
    init_db()
    print("FLEET_DB_OK", "assets=", len(list_assets()), "data_dir=", DATA_DIR)
