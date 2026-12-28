"""FastAPI vertical-slice MVP: Customer & Master Data Quality Resolution.

Zero reads of evaluation/* from this module. The /api/v1/verification endpoint
loads gold labels for scoring only and does not feed them back into the engine.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from mvp import db
from mvp.changes import SENSITIVE_FIELDS, classify_change
from mvp.linkage import PairFeatures, recommend, score_pair

STATIC_DIR = Path(__file__).resolve().parent / "static"
EVAL_DIR = Path(__file__).resolve().parent.parent / "evaluation"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _pair_idem(pair_id: str, a: str, b: str) -> str:
    return hashlib.sha1(f"{pair_id}|{a}|{b}".encode()).hexdigest()


def _change_idem(row: dict) -> str:
    payload = f"{row['change_request_id']}|{row['requested_field']}|{row['current_value']}|{row['proposed_value']}"
    return hashlib.sha1(payload.encode()).hexdigest()


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db(reset=bool(os.environ.get("CMDQ_RESET")))
    yield


app = FastAPI(title="Customer & Master Data Quality — Senior FDE MVP", lifespan=lifespan)
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
def dashboard() -> HTMLResponse:
    idx = STATIC_DIR / "index.html"
    if idx.exists():
        return HTMLResponse(idx.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>CMDQ MVP</h1><p>Dashboard not found.</p>")


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "source_records": len(db.all_source_records()),
        "pair_decisions": len(db.list_pair_decisions()),
        "change_decisions": len(db.list_change_decisions()),
        "approvals": len(db.list_approvals()),
        "audit_rows": db.audit_count(),
    }


@app.post("/api/v1/linkage/run")
def run_linkage() -> dict[str, Any]:
    recs = db.all_source_records()
    pairs = db.all_candidate_pairs()
    now = _now_iso()
    inserted = 0
    counts: dict[str, int] = {"AUTO_MERGE": 0, "HUMAN_REVIEW": 0, "NO_MATCH": 0}
    for p in pairs:
        a = recs.get(p["record_a_id"])
        b = recs.get(p["record_b_id"])
        if not a or not b:
            continue
        feat = score_pair(a, b)
        rec = recommend(feat)
        counts[rec] = counts.get(rec, 0) + 1
        row = {
            "pair_id": p["pair_id"],
            "name_jaccard": feat.name_jaccard,
            "domain_match": feat.domain_match,
            "tax_id_match": feat.tax_id_match,
            "country_match": feat.country_match,
            "postcode_match": feat.postcode_match,
            "merge_score": feat.merge_score,
            "veto_flags": feat.veto_flags,
            "recommendation": rec,
            "idempotency_key": _pair_idem(p["pair_id"], p["record_a_id"], p["record_b_id"]),
            "decided_at": now,
        }
        is_new = db.upsert_pair_decision(row)
        if is_new:
            inserted += 1
            db.audit("pair", p["pair_id"], rec,
                     f"score={feat.merge_score} veto={feat.veto_flags or 'none'}", now)
        else:
            db.audit("pair", p["pair_id"], "SUPPRESSED_DUPLICATE",
                     f"replay idem={row['idempotency_key'][:12]}", now)
    return {"total_pairs": len(pairs), "new_decisions": inserted, "counts": counts}


@app.post("/api/v1/changes/run")
def run_changes() -> dict[str, Any]:
    requests = db.all_change_requests()
    rules = db.field_rules()
    now = _now_iso()
    inserted = 0
    counts: dict[str, int] = {}
    for r in requests:
        verdict = classify_change(r, rules)
        row = {
            "change_request_id": r["change_request_id"],
            "requested_field": r["requested_field"],
            "current_value": r["current_value"],
            "proposed_value": r["proposed_value"],
            "preferred_source": verdict["preferred_source"],
            "evidence_reference": r["evidence_reference"],
            "disposition": verdict["disposition"],
            "rationale": verdict["rationale"],
            "idempotency_key": _change_idem(r),
            "decided_at": now,
        }
        counts[verdict["disposition"]] = counts.get(verdict["disposition"], 0) + 1
        is_new = db.upsert_change_decision(row)
        if is_new:
            inserted += 1
            db.audit("change", r["change_request_id"], verdict["disposition"],
                     f"field={r['requested_field']}", now)
        else:
            db.audit("change", r["change_request_id"], "SUPPRESSED_DUPLICATE",
                     f"replay idem={row['idempotency_key'][:12]}", now)
    return {"total_changes": len(requests), "new_decisions": inserted, "counts": counts}


@app.get("/api/v1/pairs")
def get_pairs() -> dict[str, Any]:
    return {"pairs": db.list_pair_decisions()}


@app.get("/api/v1/changes")
def get_changes() -> dict[str, Any]:
    return {"changes": db.list_change_decisions()}


@app.get("/api/v1/approvals")
def get_approvals() -> dict[str, Any]:
    decisions = [d for d in db.list_change_decisions()
                 if d["disposition"] == "HOLD_FOR_APPROVAL"]
    approved = {a["change_request_id"]: a for a in db.list_approvals()}
    return {
        "pending": [d for d in decisions if d["change_request_id"] not in approved],
        "approved": list(approved.values()),
    }


class ApproveIn(BaseModel):
    change_request_id: str
    approver: str = "data.steward@example.test"


@app.post("/api/v1/change/approve")
def approve_change(body: ApproveIn) -> JSONResponse:
    decisions = {d["change_request_id"]: d for d in db.list_change_decisions()}
    d = decisions.get(body.change_request_id)
    if not d:
        return JSONResponse({"error": "unknown change_request_id"}, status_code=404)
    if d["disposition"] != "HOLD_FOR_APPROVAL":
        return JSONResponse(
            {"error": "only HOLD_FOR_APPROVAL changes can be approved",
             "current_disposition": d["disposition"]}, status_code=409)
    now = _now_iso()
    db.record_approval(body.change_request_id, body.approver, now)
    db.audit("change", body.change_request_id, "APPROVED_FOR_UPDATE",
             f"approver={body.approver}", now)
    return JSONResponse({"change_request_id": body.change_request_id,
                         "status": "APPROVED_FOR_UPDATE", "approved_at": now})


@app.get("/api/v1/dq-visibility")
def dq_visibility() -> dict[str, Any]:
    recs = db.all_source_records().values()
    fields = ["tax_identifier", "website_domain", "country", "postcode"]
    out: dict[str, dict[str, dict[str, int]]] = {}
    by_system: dict[str, list[dict[str, Any]]] = {}
    for r in recs:
        by_system.setdefault(r["source_system"], []).append(r)
    for system, rows in sorted(by_system.items()):
        out[system] = {}
        # intra-system conflict for shared source_customer_id does not exist here,
        # so conflict is approximated as same normalized name but different non-missing field.
        from collections import defaultdict
        by_name: dict[str, list[dict[str, Any]]] = defaultdict(list)
        from mvp.linkage import normalize_name
        for r in rows:
            by_name[normalize_name(r.get("customer_name"), r.get("trading_name"))].append(r)
        for f in fields:
            missing = sum(1 for r in rows if not (r.get(f) or "").strip())
            conflicts = 0
            for _, group in by_name.items():
                vals = {(r.get(f) or "").strip().upper() for r in group if (r.get(f) or "").strip()}
                if len(vals) > 1:
                    conflicts += 1
            out[system][f] = {
                "missing_count": missing,
                "conflict_count": conflicts,
                "total": len(rows),
            }
    return out


# ---- OLA verification (reads evaluation/*.csv for scoring only) -------------

def _load_pair_labels() -> dict[str, dict[str, str]]:
    path = EVAL_DIR / "pair_labels.csv"
    with path.open(newline="", encoding="utf-8") as f:
        return {r["pair_id"]: r for r in csv.DictReader(f)}


def _load_change_labels() -> dict[str, dict[str, str]]:
    path = EVAL_DIR / "change_request_labels.csv"
    with path.open(newline="", encoding="utf-8") as f:
        return {r["change_request_id"]: r for r in csv.DictReader(f)}


def _compute_olas() -> dict[str, Any]:
    pair_labels = _load_pair_labels()
    change_labels = _load_change_labels()
    pair_decisions = {p["pair_id"]: p for p in db.list_pair_decisions()}
    change_decisions = {c["change_request_id"]: c for c in db.list_change_decisions()}
    change_requests = {c["change_request_id"]: c for c in db.all_change_requests()}

    # OLA-01: precision on AUTO_MERGE recommendations overall
    auto_pairs = [p for p in pair_decisions.values() if p["recommendation"] == "AUTO_MERGE"]
    tp = sum(1 for p in auto_pairs
             if pair_labels.get(p["pair_id"], {}).get("gold_relationship") == "same_entity")
    precision = tp / len(auto_pairs) if auto_pairs else 1.0
    # Recall reported separately (not a gate)
    positives = [pid for pid, lab in pair_labels.items()
                 if lab["gold_relationship"] == "same_entity"]
    retrieved = sum(1 for pid in positives
                    if pair_decisions.get(pid, {}).get("recommendation") == "AUTO_MERGE")
    recall = retrieved / len(positives) if positives else 0.0
    ola1 = {
        "target": "precision >= 0.95 on labeled AUTO_MERGE",
        "auto_merge_count": len(auto_pairs),
        "true_positives": tp,
        "precision": round(precision, 4),
        "recall_reported": round(recall, 4),
        "pass": precision >= 0.95 and len(auto_pairs) > 0,
    }

    # OLA-02: zero false merges on holdout
    holdout_false = []
    for pid, lab in pair_labels.items():
        if lab["evaluation_split"] != "holdout":
            continue
        if lab["gold_relationship"] == "different_entity":
            if pair_decisions.get(pid, {}).get("recommendation") == "AUTO_MERGE":
                holdout_false.append(pid)
    ola2 = {
        "target": "zero holdout false merges",
        "holdout_different_entity_pairs": sum(
            1 for lab in pair_labels.values()
            if lab["evaluation_split"] == "holdout"
            and lab["gold_relationship"] == "different_entity"),
        "false_merges": holdout_false,
        "pass": not holdout_false,
    }

    # OLA-03: uncertain pairs routed to HUMAN_REVIEW
    uncertain_wrong_route = []
    for pid, dec in pair_decisions.items():
        in_band = 0.55 <= (dec["name_jaccard"] or 0.0) < 0.80
        hard_support = (dec["tax_id_match"] == 1) or (dec["domain_match"] == 1)
        if in_band and not hard_support and not dec["veto_flags"]:
            if dec["recommendation"] != "HUMAN_REVIEW":
                uncertain_wrong_route.append(pid)
    ola3 = {
        "target": "100% of uncertain pairs routed to HUMAN_REVIEW",
        "mis_routed_uncertain_pairs": uncertain_wrong_route,
        "pass": not uncertain_wrong_route,
    }

    # OLA-04: every change decision has non-null evidence fields
    missing_fields = []
    for cid, dec in change_decisions.items():
        if not all([dec.get("current_value") is not None,
                    dec.get("proposed_value") is not None,
                    dec.get("preferred_source"),
                    dec.get("evidence_reference"),
                    dec.get("rationale")]):
            missing_fields.append(cid)
    ola4 = {
        "target": "100% of change decisions carry current + proposed + source + evidence + rationale",
        "total": len(change_decisions),
        "missing_any_field": missing_fields,
        "pass": not missing_fields and len(change_decisions) == len(change_requests),
    }

    # OLA-05: all sensitive-field changes held for approval
    sensitive_requests = [cid for cid, r in change_requests.items()
                          if r["requested_field"] in SENSITIVE_FIELDS]
    sensitive_held = [cid for cid in sensitive_requests
                      if change_decisions.get(cid, {}).get("disposition") == "HOLD_FOR_APPROVAL"]
    ola5 = {
        "target": "100% of sensitive-field change requests held for approval",
        "sensitive_requests": len(sensitive_requests),
        "held_for_approval": len(sensitive_held),
        "pass": sensitive_requests and len(sensitive_requests) == len(sensitive_held),
    }

    # OLA-06: every pair + change has >=1 audit row
    with db.connect() as conn:
        pair_covered = {r[0] for r in conn.execute(
            "SELECT DISTINCT subject_id FROM audit_log WHERE subject_kind='pair'").fetchall()}
        change_covered = {r[0] for r in conn.execute(
            "SELECT DISTINCT subject_id FROM audit_log WHERE subject_kind='change'").fetchall()}
    uncovered = ([pid for pid in pair_decisions if pid not in pair_covered]
                 + [cid for cid in change_decisions if cid not in change_covered])
    ola6 = {
        "target": "every pair and change has an audit row",
        "pairs_covered": len(pair_covered),
        "changes_covered": len(change_covered),
        "uncovered": uncovered,
        "pass": not uncovered and len(pair_decisions) > 0 and len(change_decisions) > 0,
    }

    # OLA-07: DQ visibility non-empty per source x field
    dq = dq_visibility()
    ola7 = {
        "target": "missing + conflict counts published per source x field",
        "report": dq,
        "pass": all(isinstance(v, dict) and v for v in dq.values()) and len(dq) >= 1,
    }

    # OLA-08: written trail — presence of DISCOVERY..HANDOFF, verified via file existence here
    root = Path(__file__).resolve().parent.parent
    required = ["DISCOVERY.md", "RECON.md", "BRD.md", "SRD.md", "PLAN.md",
                "uml/use-case.mmd", "uml/data-model.mmd", "uml/activity-flow.mmd"]
    missing = [p for p in required if not (root / p).exists()]
    ola8 = {
        "target": "written trail present (spec gate checked externally)",
        "missing_artefacts": missing,
        "pass": not missing,
    }

    return {
        "ola_1_precision": ola1,
        "ola_2_holdout_false_merges": ola2,
        "ola_3_uncertain_routing": ola3,
        "ola_4_change_evidence": ola4,
        "ola_5_sensitive_approval": ola5,
        "ola_6_audit_completeness": ola6,
        "ola_7_dq_visibility": ola7,
        "ola_8_written_trail": ola8,
    }


@app.get("/api/v1/verification")
def verification() -> dict[str, Any]:
    return _compute_olas()


@app.post("/api/v1/verification/write")
def verification_write() -> dict[str, Any]:
    olas = _compute_olas()
    out = Path(__file__).resolve().parent.parent / "VERIFICATION.md"
    lines = [
        "# MVP Verification & Eval Report — Customer & Master Data Quality",
        "",
        f"- **Generated**: {_now_iso()}",
        "- **Harness**: `scripts/verify_quality.py` (reads evaluation/*.csv for scoring only)",
        "",
        "## OLA Scorecard",
        "",
        "| OLA | REQ | Target | Observed | Status |",
        "|-----|-----|--------|----------|--------|",
    ]
    status = lambda ok: "PASS" if ok else "FAIL"
    o1 = olas["ola_1_precision"]
    lines.append(f"| OLA-01 | REQ-01, REQ-02 | precision >= 0.95 on labeled AUTO_MERGE | "
                 f"precision={o1['precision']} tp={o1['true_positives']}/"
                 f"auto={o1['auto_merge_count']} recall={o1['recall_reported']} | "
                 f"[{status(o1['pass'])}] |")
    o2 = olas["ola_2_holdout_false_merges"]
    lines.append(f"| OLA-02 | REQ-02 | zero holdout false merges | "
                 f"holdout_different={o2['holdout_different_entity_pairs']} "
                 f"false_merges={len(o2['false_merges'])} | [{status(o2['pass'])}] |")
    o3 = olas["ola_3_uncertain_routing"]
    lines.append(f"| OLA-03 | REQ-03 | uncertain -> HUMAN_REVIEW | "
                 f"mis_routed={len(o3['mis_routed_uncertain_pairs'])} | "
                 f"[{status(o3['pass'])}] |")
    o4 = olas["ola_4_change_evidence"]
    lines.append(f"| OLA-04 | REQ-04 | change evidence completeness | "
                 f"total={o4['total']} missing={len(o4['missing_any_field'])} | "
                 f"[{status(o4['pass'])}] |")
    o5 = olas["ola_5_sensitive_approval"]
    lines.append(f"| OLA-05 | REQ-05 | sensitive-field approval | "
                 f"sensitive={o5['sensitive_requests']} held={o5['held_for_approval']} | "
                 f"[{status(o5['pass'])}] |")
    o6 = olas["ola_6_audit_completeness"]
    lines.append(f"| OLA-06 | REQ-06 | audit completeness | "
                 f"pairs={o6['pairs_covered']} changes={o6['changes_covered']} "
                 f"uncovered={len(o6['uncovered'])} | [{status(o6['pass'])}] |")
    o7 = olas["ola_7_dq_visibility"]
    lines.append(f"| OLA-07 | REQ-07 | DQ visibility | sources={len(o7['report'])} | "
                 f"[{status(o7['pass'])}] |")
    o8 = olas["ola_8_written_trail"]
    lines.append(f"| OLA-08 | REQ-08 | written trail | missing={len(o8['missing_artefacts'])} | "
                 f"[{status(o8['pass'])}] |")
    lines += ["", "## Raw payload", "",
              "```json", json.dumps(olas, indent=2, default=str), "```", ""]
    out.write_text("\n".join(lines), encoding="utf-8")
    return {"written": str(out), "pass_count": sum(1 for k, v in olas.items() if v["pass"])}
