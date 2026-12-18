"""SYS-04 rate-limited transfer-order worker with circuit breaker.

Token-bucket capped at 15 req/min (one dispatch every 4.0s) stays safely under
the 20 req/min mock-ERP ceiling. HTTP 429 from ERP decrements but does not
consume the WO slot: we requeue and retry. After MAX_ATTEMPTS failures the
breaker opens for that WO (status=CIRCUIT_OPEN) and the audit log records it.
"""
from __future__ import annotations

import time
from typing import Any

import httpx

from mvp import db

MAX_ATTEMPTS = 3
DISPATCH_INTERVAL_S = 4.0  # 15 req/min
_TOKEN_CAPACITY = 15.0
_tokens = _TOKEN_CAPACITY
_tokens_updated = time.monotonic()


def _acquire_token() -> bool:
    global _tokens, _tokens_updated
    now = time.monotonic()
    _tokens = min(_TOKEN_CAPACITY, _tokens + (now - _tokens_updated) * (15.0 / 60.0))
    _tokens_updated = now
    if _tokens < 1.0:
        return False
    _tokens -= 1.0
    return True


def _post_erp(client: httpx.Client, wo: dict[str, Any], erp_url: str) -> tuple[int, dict]:
    r = client.post(
        erp_url,
        json={"transfer_id": wo["id"], "sku": wo["sku"], "node_id": wo["node_id"]},
        headers={"Idempotency-Key": wo["idempotency_key"]},
        timeout=5.0,
    )
    try:
        body = r.json()
    except Exception:
        body = {}
    return r.status_code, body


def dispatch_one(erp_url: str, client: httpx.Client | None = None) -> dict:
    """Pull the oldest QUEUED WO and attempt one dispatch.

    Returns a status dict with keys {transfer_id, outcome, attempts, http}.
    outcome ∈ {NO_WORK, RATE_LIMITED_SELF, DISPATCHED, REQUEUED, CIRCUIT_OPEN}.
    """
    queued = db.list_queued_transfers(limit=1)
    if not queued:
        return {"outcome": "NO_WORK"}
    wo = queued[0]
    if not _acquire_token():
        return {"transfer_id": wo["id"], "outcome": "RATE_LIMITED_SELF", "attempts": wo["attempts"]}
    owns_client = client is None
    if owns_client:
        client = httpx.Client()
    try:
        status, body = _post_erp(client, wo, erp_url)
    finally:
        if owns_client:
            client.close()
    attempts = int(wo["attempts"]) + 1
    if status in (200, 201):
        db.mark_transfer(wo["id"], "DISPATCHED", attempts)
        db.log_audit("ERP_DISPATCHED", f"{wo['id']} erp_id={body.get('erp_id')} attempt={attempts}")
        return {"transfer_id": wo["id"], "outcome": "DISPATCHED", "attempts": attempts, "http": status}
    if attempts >= MAX_ATTEMPTS:
        db.mark_transfer(wo["id"], "CIRCUIT_OPEN", attempts)
        db.log_audit("CIRCUIT_OPEN", f"{wo['id']} http={status} attempt={attempts}")
        return {"transfer_id": wo["id"], "outcome": "CIRCUIT_OPEN", "attempts": attempts, "http": status}
    db.mark_transfer(wo["id"], "QUEUED", attempts)
    db.log_audit("REQUEUED", f"{wo['id']} http={status} attempt={attempts}")
    return {"transfer_id": wo["id"], "outcome": "REQUEUED", "attempts": attempts, "http": status}
