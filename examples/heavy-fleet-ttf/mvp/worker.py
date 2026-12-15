"""Rate-limited ERP dispatch worker with circuit-breaker (max 3 retries)."""
from __future__ import annotations

import asyncio
import time
import uuid
from typing import Any

import httpx

from mvp import db

ERP_URL = "http://127.0.0.1:8000/mock-erp/work-orders"
MAX_ATTEMPTS = 3
DISPATCH_INTERVAL_S = 5.0  # ~12 req/min
_force_429 = False


def set_mock_erp_mode(mode: str) -> str:
    """`always_429` forces the mock ERP to throttle; `bucket` restores the 15/min limiter."""
    global _force_429
    _force_429 = mode == "always_429"
    return "always_429" if _force_429 else "bucket"


def mock_should_limit() -> bool:
    return _force_429 or not erp_bucket.allow()


class RateLimitedWorker:
    def __init__(self) -> None:
        self._task: asyncio.Task[None] | None = None
        self._stop = asyncio.Event()

    async def start(self) -> None:
        if self._task is None or self._task.done():
            self._stop.clear()
            self._task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        self._stop.set()
        if self._task:
            await self._task

    async def _loop(self) -> None:
        async with httpx.AsyncClient(timeout=5.0) as client:
            while not self._stop.is_set():
                for wo in db.queued_work_orders():
                    await self._dispatch(client, wo)
                try:
                    await asyncio.wait_for(self._stop.wait(), timeout=DISPATCH_INTERVAL_S)
                except asyncio.TimeoutError:
                    pass

    async def _dispatch(self, client: httpx.AsyncClient, wo: dict[str, Any]) -> None:
        attempts = int(wo["attempts"])
        if attempts >= MAX_ATTEMPTS:
            open_circuit(wo, attempts)
            return
        headers = {"Idempotency-Key": wo["idempotency_key"]}
        payload = {
            "asset_id": wo["asset_id"],
            "priority": wo["priority"],
            "idempotency_key": wo["idempotency_key"],
        }
        try:
            resp = await client.post(ERP_URL, json=payload, headers=headers)
            if resp.status_code in (200, 201):
                data = resp.json()
                erp_no = data.get("erp_wo_number", f"ERP-{uuid.uuid4().hex[:8].upper()}")
                db.mark_work_order(wo["id"], "DISPATCHED", erp_wo_number=erp_no, attempts=attempts)
                db.log_audit(wo["asset_id"], "DISPATCHED", f"erp_wo_number={erp_no}")
            elif resp.status_code == 429:
                result = record_rate_limit(wo)
                await asyncio.sleep(1.0 * int(result["attempts"]))
            else:
                attempts += 1
                db.mark_work_order(wo["id"], "QUEUED", attempts=attempts)
                db.log_audit(
                    wo["asset_id"],
                    "ERP_ERROR",
                    f"HTTP {resp.status_code}; attempt {attempts}",
                )
        except Exception as exc:  # noqa: BLE001
            attempts += 1
            db.mark_work_order(wo["id"], "QUEUED", attempts=attempts)
            db.log_audit(wo["asset_id"], "ERP_EXCEPTION", str(exc))


def open_circuit(wo: dict[str, Any], attempts: int) -> dict[str, Any]:
    db.mark_work_order(wo["id"], "CIRCUIT_OPEN", attempts=attempts)
    db.log_audit(
        wo["asset_id"],
        "CIRCUIT_BREAKER",
        f"Work order {wo['id']} tripped circuit after {attempts} attempts",
    )
    return {"dispatched": 0, "status": "CIRCUIT_OPEN", "attempts": attempts, "work_order_id": wo["id"]}


def record_rate_limit(wo: dict[str, Any]) -> dict[str, Any]:
    attempts = int(wo["attempts"]) + 1
    db.mark_work_order(wo["id"], "QUEUED", attempts=attempts)
    db.log_audit(
        wo["asset_id"],
        "RATE_LIMIT_BACKOFF",
        f"HTTP 429; attempt {attempts}/{MAX_ATTEMPTS}",
    )
    wo["attempts"] = attempts
    return {"dispatched": 0, "status": "RATE_LIMITED", "attempts": attempts, "work_order_id": wo["id"]}


# Simple in-memory rate limiter for mock ERP (15 req/min)
class TokenBucket:
    def __init__(self, rate_per_min: int = 15) -> None:
        self.capacity = rate_per_min
        self.tokens = float(rate_per_min)
        self.rate = rate_per_min / 60.0
        self.updated = time.monotonic()

    def allow(self) -> bool:
        now = time.monotonic()
        elapsed = now - self.updated
        self.updated = now
        self.tokens = min(self.capacity, self.tokens + elapsed * self.rate)
        if self.tokens >= 1.0:
            self.tokens -= 1.0
            return True
        return False


erp_bucket = TokenBucket(15)
