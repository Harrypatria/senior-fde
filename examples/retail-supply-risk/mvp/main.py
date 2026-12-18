"""Retail supply risk FastAPI MVP."""
from __future__ import annotations

import os
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from mvp import db, worker
from mvp.lead_time import fit_lead_times

STATIC = Path(__file__).resolve().parent / "static"
_lane_cache: dict[str, dict] = {}
_erp_tokens = 20.0
_erp_updated = time.monotonic()
_erp_force_429 = False  # test-only: forces 429 for burst/circuit-breaker tests


def _refresh() -> None:
    lanes = {n["supplier_lane"] for n in db.list_nodes()}
    for lane in lanes:
        _lane_cache[lane] = fit_lead_times(db.lead_history(lane))


@asynccontextmanager
async def lifespan(app: FastAPI):
    # reset only if explicitly requested; on Windows the DB file can be held
    # by a prior uvicorn child that outlived its parent job and unlink would fail.
    db.init_db(reset=bool(os.environ.get("RETAIL_FDE_RESET")))
    _refresh()
    yield


app = FastAPI(title="Retail Supply Risk — Senior FDE MVP", lifespan=lifespan)
if STATIC.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")


class RiskIn(BaseModel):
    node_id: str
    sku: str
    on_hand: float | None = None
    velocity_per_day: float | None = None
    promo_uplift: float | None = None
    promo_week: str | None = None  # ISO-week bucket; defaults to current UTC ISO week


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def dash():
    p = STATIC / "index.html"
    return HTMLResponse(p.read_text(encoding="utf-8") if p.exists() else "<h1>Retail Risk MVP</h1>")


@app.get("/api/v1/lead-times")
def lead_times():
    return _lane_cache


@app.get("/api/v1/nodes")
def nodes():
    out = []
    for n in db.list_nodes():
        vel = max(float(n["velocity_per_day"]) * float(n["promo_uplift"]), 1e-6)
        dos = float(n["on_hand"]) / vel
        risk = "HIGH" if dos < float(n["promo_cover_days"]) else "OK"
        lt = _lane_cache.get(n["supplier_lane"], {})
        out.append({**n, "dos_days": round(dos, 2), "risk": risk, "lead_p50": lt.get("p50"), "lead_p90": lt.get("p90")})
    return out


@app.post("/api/v1/risk")
def risk(body: RiskIn):
    nodes = { (n["node_id"], n["sku"]): n for n in db.list_nodes() }
    n = nodes.get((body.node_id, body.sku))
    if not n:
        return JSONResponse({"decision": "UNKNOWN_NODE_SKU"}, status_code=404)
    on_hand = body.on_hand if body.on_hand is not None else float(n["on_hand"])
    velocity = body.velocity_per_day if body.velocity_per_day is not None else float(n["velocity_per_day"])
    uplift = body.promo_uplift if body.promo_uplift is not None else float(n["promo_uplift"])
    base_cover = float(n["promo_cover_days"])
    lt = _lane_cache.get(n["supplier_lane"], {})
    p50 = lt.get("p50")
    # REQ-02: cover must absorb supplier lead time; use max(contract cover, P50 lead).
    cover = max(base_cover, float(p50) if p50 is not None else 0.0)
    dos = on_hand / max(velocity * uplift, 1e-6)
    if dos >= cover:
        db.log_audit("HEALTHY", f"{body.node_id}/{body.sku} dos={dos:.2f}")
        return JSONResponse({"decision": "HEALTHY", "dos_days": round(dos, 2)}, status_code=202)
    if db.has_open_transfer(body.sku, body.node_id):
        db.log_audit("SUPPRESSED_DUPLICATE", f"{body.node_id}/{body.sku}")
        return JSONResponse({"decision": "SUPPRESSED_DUPLICATE", "dos_days": round(dos, 2)}, status_code=202)
    import datetime as _dt
    promo_week = body.promo_week or _dt.datetime.now(_dt.timezone.utc).strftime("%GW%V")
    idem = f"{body.sku}:{body.node_id}:{promo_week}"
    tid = f"TO-{uuid.uuid4().hex[:8].upper()}"
    if not db.insert_transfer(tid, body.sku, body.node_id, idem):
        db.log_audit("SUPPRESSED_DUPLICATE", idem)
        return JSONResponse({"decision": "SUPPRESSED_DUPLICATE", "dos_days": round(dos, 2)}, status_code=202)
    db.log_audit("TRANSFER_QUEUED", f"{tid} {idem}")
    return JSONResponse(
        {"decision": "TRANSFER_QUEUED", "transfer_id": tid, "dos_days": round(dos, 2)},
        status_code=202,
    )


@app.post("/mock-erp/transfer-orders")
def mock_erp():
    global _erp_tokens, _erp_updated
    if _erp_force_429:
        return JSONResponse({"error": "rate_limited"}, status_code=429)
    now = time.monotonic()
    _erp_tokens = min(20.0, _erp_tokens + (now - _erp_updated) * (20.0 / 60.0))
    _erp_updated = now
    if _erp_tokens < 1.0:
        return JSONResponse({"error": "rate_limited"}, status_code=429)
    _erp_tokens -= 1.0
    return JSONResponse({"status": "CREATED", "erp_id": f"ERP-{uuid.uuid4().hex[:6].upper()}"}, status_code=201)


@app.post("/mock-erp/force-429")
def mock_erp_force(on: bool = True):
    """Test-only: toggle mock ERP into always-429 mode to exercise the breaker."""
    global _erp_force_429
    _erp_force_429 = bool(on)
    return {"force_429": _erp_force_429}


@app.post("/api/v1/dispatch-once")
def dispatch_once(request: Request, erp_url: str | None = None):
    # Default to the same process so the worker always talks to its own mock ERP,
    # whatever port uvicorn is on. Override by passing ?erp_url=... in production.
    url = erp_url or str(request.base_url).rstrip("/") + "/mock-erp/transfer-orders"
    return worker.dispatch_one(url)
