"""FastAPI vertical-slice MVP: Kaplan-Meier PdM + governed ERP writeback."""
from __future__ import annotations

import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from mvp import db
from mvp.kaplan_meier import fit_kaplan_meier, survival_at
from mvp.worker import RateLimitedWorker, erp_bucket

STATIC_DIR = Path(__file__).resolve().parent / "static"
LEAD_TIME_HOURS = 240.0
IDLE_LOAD_PCT = 15.0
VIB_SEVERE = 4.5
OIL_SEVERE = 82.0
LOAD_SEVERE = 80.0

worker = RateLimitedWorker()
_km_cache: dict[str, dict] = {}


def _refresh_km() -> None:
    for regime in ("STANDARD_DUTY", "SEVERE_DUTY"):
        obs = db.fetch_history(regime)
        _km_cache[regime] = fit_kaplan_meier(obs)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db(reset=True)
    _refresh_km()
    # Worker is optional: auto-start can deadlock under single-worker uvicorn
    # when the worker HTTP-calls this same process. Enable with SENIOR_FDE_WORKER=1.
    import os
    if os.environ.get("SENIOR_FDE_WORKER", "0") == "1":
        await worker.start()
    yield
    if os.environ.get("SENIOR_FDE_WORKER", "0") == "1":
        await worker.stop()


app = FastAPI(title="Heavy Fleet PdM — Senior FDE MVP", lifespan=lifespan)
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class TelemetryIn(BaseModel):
    asset_id: str
    engine_hours: float = Field(ge=0)
    vibration_rms_mms: float = Field(ge=0)
    oil_temp_c: float
    load_factor_pct: float = Field(ge=0, le=100)


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "queued_work_orders": len(db.queued_work_orders())}


@app.get("/", response_class=HTMLResponse)
def dashboard() -> HTMLResponse:
    index = STATIC_DIR / "index.html"
    if index.exists():
        return HTMLResponse(index.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>Heavy Fleet PdM MVP</h1><p>Dashboard not found.</p>")


@app.get("/api/v1/survival-curves")
def survival_curves() -> dict[str, Any]:
    out: dict[str, Any] = {}
    for regime, km in _km_cache.items():
        out[regime] = {
            "times": [pt["hours"] for pt in km["curve"]],
            "survival": [pt["survival_prob"] for pt in km["curve"]],
            "median_ttf": km["median_ttf"],
            "total_runs": km["total_runs"],
            "censored_runs": km["censored_runs"],
        }
    return out


@app.get("/api/v1/assets")
def assets() -> list[dict[str, Any]]:
    result = []
    for a in db.list_assets():
        regime = (
            "SEVERE_DUTY"
            if "SEVERE" in (a.get("health_status") or "")
            else "STANDARD_DUTY"
        )
        km = _km_cache.get(regime) or _km_cache["STANDARD_DUTY"]
        hours = float(a["engine_hours"])
        rul = max(0.0, km["median_ttf"] - hours)
        result.append(
            {
                **a,
                "regime": regime,
                "survival_prob": survival_at(km["curve"], hours),
                "median_ttf": km["median_ttf"],
                "rul_hours": round(rul, 1),
            }
        )
    return result


@app.post("/api/v1/telemetry")
def ingest_telemetry(body: TelemetryIn) -> JSONResponse:
    asset = db.get_asset(body.asset_id)
    if not asset:
        return JSONResponse({"decision": "UNKNOWN_ASSET"}, status_code=404)

    if body.load_factor_pct < IDLE_LOAD_PCT:
        db.log_audit(body.asset_id, "IGNORED_IDLE", f"load_factor_pct={body.load_factor_pct}")
        return JSONResponse(
            {"decision": "IGNORED_IDLE", "asset_id": body.asset_id}, status_code=202
        )

    severe = body.vibration_rms_mms > VIB_SEVERE or (
        body.oil_temp_c > OIL_SEVERE and body.load_factor_pct > LOAD_SEVERE
    )
    regime = "SEVERE_DUTY" if severe else "STANDARD_DUTY"
    km = _km_cache[regime]
    rul = max(0.0, km["median_ttf"] - body.engine_hours)
    survival = survival_at(km["curve"], body.engine_hours)

    if rul >= LEAD_TIME_HOURS:
        status = "HEALTHY_MONITORING"
        db.update_asset_hours_status(body.asset_id, body.engine_hours, status)
        db.log_audit(
            body.asset_id, status, f"regime={regime} rul={rul:.1f} S={survival:.4f}"
        )
        return JSONResponse(
            {
                "decision": status,
                "regime": regime,
                "rul_hours": round(rul, 1),
                "survival_prob": survival,
                "median_ttf": km["median_ttf"],
            },
            status_code=202,
        )

    if db.has_open_work_order(body.asset_id):
        db.log_audit(body.asset_id, "SUPPRESSED_DUPLICATE", f"regime={regime}")
        db.update_asset_hours_status(body.asset_id, body.engine_hours, "SUPPRESSED_DUPLICATE")
        return JSONResponse(
            {
                "decision": "SUPPRESSED_DUPLICATE",
                "regime": regime,
                "rul_hours": round(rul, 1),
            },
            status_code=202,
        )

    spare_qty = int(asset["spare_qty"])
    priority = (
        "PRIORITY_1_EXPEDITE_PARTS" if spare_qty == 0 else "PRIORITY_2_PLANNED_SWAP"
    )
    idem = f"{body.asset_id}:{regime}:{int(km['median_ttf'])}"
    wo_id = f"WO-{uuid.uuid4().hex[:10].upper()}"
    inserted = db.insert_work_order(wo_id, body.asset_id, idem, priority)
    if not inserted:
        db.log_audit(body.asset_id, "SUPPRESSED_DUPLICATE", f"idem={idem}")
        db.update_asset_hours_status(body.asset_id, body.engine_hours, "SUPPRESSED_DUPLICATE")
        return JSONResponse(
            {
                "decision": "SUPPRESSED_DUPLICATE",
                "regime": regime,
                "rul_hours": round(rul, 1),
            },
            status_code=202,
        )

    db.update_asset_hours_status(body.asset_id, body.engine_hours, "WORK_ORDER_QUEUED")
    db.log_audit(
        body.asset_id,
        "WORK_ORDER_QUEUED",
        f"wo_id={wo_id} priority={priority} spare_qty={spare_qty}",
    )
    return JSONResponse(
        {
            "decision": "WORK_ORDER_QUEUED",
            "work_order_id": wo_id,
            "priority": priority,
            "regime": regime,
            "rul_hours": round(rul, 1),
            "survival_prob": survival,
            "median_ttf": km["median_ttf"],
        },
        status_code=202,
    )



@app.post("/api/v1/dispatch-once")
async def dispatch_once() -> dict:
    """Process one queued work order synchronously (eval / demo helper)."""
    import httpx
    from mvp.worker import ERP_URL, MAX_ATTEMPTS
    queued = db.queued_work_orders()
    if not queued:
        return {"dispatched": 0}
    wo = queued[0]
    attempts = int(wo["attempts"])
    if attempts >= MAX_ATTEMPTS:
        db.mark_work_order(wo["id"], "CIRCUIT_OPEN", attempts=attempts)
        return {"dispatched": 0, "status": "CIRCUIT_OPEN"}
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            resp = await client.post(
                ERP_URL,
                json={
                    "asset_id": wo["asset_id"],
                    "priority": wo["priority"],
                    "idempotency_key": wo["idempotency_key"],
                },
                headers={"Idempotency-Key": wo["idempotency_key"]},
            )
            if resp.status_code in (200, 201):
                data = resp.json()
                erp_no = data.get("erp_wo_number", "ERP-LOCAL")
                db.mark_work_order(wo["id"], "DISPATCHED", erp_wo_number=erp_no, attempts=attempts)
                return {"dispatched": 1, "erp_wo_number": erp_no}
            if resp.status_code == 429:
                attempts += 1
                db.mark_work_order(wo["id"], "QUEUED", attempts=attempts)
                return {"dispatched": 0, "status": "RATE_LIMITED", "attempts": attempts}
            attempts += 1
            db.mark_work_order(wo["id"], "QUEUED", attempts=attempts)
            return {"dispatched": 0, "status": f"HTTP_{resp.status_code}", "attempts": attempts}
        except Exception as exc:  # noqa: BLE001
            attempts += 1
            db.mark_work_order(wo["id"], "QUEUED", attempts=attempts)
            return {"dispatched": 0, "status": "ERROR", "detail": str(exc)}


@app.post("/mock-erp/work-orders")
async def mock_erp(request: Request) -> JSONResponse:
    if not erp_bucket.allow():
        return JSONResponse({"error": "rate_limited"}, status_code=429)
    body = await request.json()
    erp_no = f"ERP-{uuid.uuid4().hex[:8].upper()}"
    return JSONResponse(
        {"erp_wo_number": erp_no, "status": "CREATED", "echo": body},
        status_code=201,
    )


@app.get("/api/v1/audit")
def audit_tail(limit: int = 25) -> list[dict[str, Any]]:
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]
