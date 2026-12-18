"""Runtime proof: Kaplan-Meier risk wiring + SYS-04 worker burst test.

Exercises the retail-supply-risk FastAPI app in-process via TestClient.
Writes to a scratch SQLite file so repeated runs are idempotent.
"""
from __future__ import annotations
import os
import sys
import time as _t
from pathlib import Path

SHOWCASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SHOWCASE))
os.environ["RETAIL_FDE_DB"] = str(SHOWCASE / "mvp" / "retail_risk.verify.db")
Path(os.environ["RETAIL_FDE_DB"]).unlink(missing_ok=True)

from fastapi.testclient import TestClient  # noqa: E402
from mvp.main import app  # noqa: E402
from mvp import worker  # noqa: E402

worker._tokens = worker._TOKEN_CAPACITY
worker._tokens_updated = _t.monotonic()


def ok(cond: bool, msg: str) -> bool:
    print(f"[{'PASS' if cond else 'FAIL'}] {msg}")
    return cond


all_pass = True
with TestClient(app) as c:
    lt = c.get("/api/v1/lead-times").json()
    dairy = lt["LANE-DAIRY-A"]
    all_pass &= ok(abs(dairy["p50"] - 2.5) < 0.01,
                   f"KM P50(LANE-DAIRY-A) = {dairy['p50']} (expected 2.5)")
    all_pass &= ok(dairy["p90"] is None,
                   f"KM P90(LANE-DAIRY-A) = {dairy['p90']} (expected None)")
    all_pass &= ok(0 < dairy["censored_share"] < 1,
                   f"censored_share = {dairy['censored_share']}")

    nodes = c.get("/api/v1/nodes").json()
    all_pass &= ok(any(n.get("lead_p90") is None for n in nodes),
                   "API surfaces lead_p90=null to callers")

    targets = [(n["node_id"], n["sku"]) for n in nodes][:3]
    queued = []
    for nid, sku in targets:
        r = c.post("/api/v1/risk", json={"node_id": nid, "sku": sku, "on_hand": 0.0}).json()
        if r.get("decision") == "TRANSFER_QUEUED":
            queued.append(r["transfer_id"])
    all_pass &= ok(len(queued) >= 2, f"queued {len(queued)} WOs for burst test")

    c.post("/mock-erp/force-429?on=true")

    def fake_post(_client, wo, _url):
        r = c.post(
            "/mock-erp/transfer-orders",
            json={"transfer_id": wo["id"], "sku": wo["sku"], "node_id": wo["node_id"]},
            headers={"Idempotency-Key": wo["idempotency_key"]},
        )
        try:
            body = r.json()
        except Exception:
            body = {}
        return r.status_code, body

    worker._post_erp = fake_post

    outcomes = [worker.dispatch_one("x", client=None) for _ in range(worker.MAX_ATTEMPTS)]
    all_pass &= ok(outcomes[0]["outcome"] == "REQUEUED" and outcomes[0]["http"] == 429,
                   f"attempt 1: {outcomes[0]}")
    all_pass &= ok(outcomes[1]["outcome"] == "REQUEUED" and outcomes[1]["http"] == 429,
                   f"attempt 2: {outcomes[1]}")
    all_pass &= ok(outcomes[2]["outcome"] == "CIRCUIT_OPEN" and outcomes[2]["attempts"] == 3,
                   f"attempt 3: breaker open -> {outcomes[2]}")

    c.post("/mock-erp/force-429?on=false")
    rec = worker.dispatch_one("x", client=None)
    all_pass &= ok(rec["outcome"] == "DISPATCHED" and rec["http"] == 201,
                   f"recovery dispatch: {rec}")

print()
print("ALL PASS" if all_pass else "SOME FAILED")
sys.exit(0 if all_pass else 1)
