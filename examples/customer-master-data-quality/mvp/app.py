"""Streamlit viewer for the Customer Master Data Quality MVP.

Reuses the exact modules that back the FastAPI service and the headless
verification harness (mvp/linkage.py, mvp/changes.py, mvp/db.py), so
numbers shown here and numbers printed by scripts/verify_quality.py are
produced by the same code paths.

Run from examples/customer-master-data-quality/mvp/:
    pip install -r requirements.txt
    streamlit run app.py
"""
from __future__ import annotations

import csv
import sqlite3
import sys
from collections import Counter
from pathlib import Path

import pandas as pd
import streamlit as st

import db as dbm
from changes import SENSITIVE_FIELDS, classify_change
from linkage import recommend, score_pair

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mvp import main as api  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data"
EVAL = Path(__file__).resolve().parent.parent / "evaluation"

st.set_page_config(
    page_title="Customer Master Data Quality · Senior FDE",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSS = """
<style>
:root {
  --ink-900:#0f1113; --ink-800:#1b1e22; --ink-700:#2e3238; --ink-500:#5f6670;
  --ink-400:#8a9099; --ink-300:#c9ccd1; --ink-200:#e7e9ec; --ink-100:#f2f3f5;
  --ink-50:#f9fafb; --surface:#ffffff;
  --ok:#0a6b3b; --warn:#8a5a00; --danger:#8b1b1b;
  --ok-bg:#e6f4ec; --warn-bg:#fdf3dc; --danger-bg:#fbe8e8;
}
html, body, [data-testid="stAppViewContainer"] {
  background: var(--ink-50) !important; color: var(--ink-900) !important;
  font-family:'Inter',-apple-system,'Segoe UI',Roboto,sans-serif;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1480px; padding-top: 1.2rem; padding-bottom: 3rem; }
h1, h2, h3 { color: var(--ink-900); letter-spacing: -0.01em; }
h1 { font-size: 1.6rem; font-weight: 700; margin-bottom: 0.2rem; }
h2 { font-size: 1.15rem; font-weight: 600; margin-top: 0.6rem; }
h3 { font-size: 0.95rem; font-weight: 600; color: var(--ink-700); }
p, li, span, div { color: var(--ink-800); }
.kpi { background: var(--surface); border: 1px solid var(--ink-200);
       border-radius: 10px; padding: 14px 16px; }
.kpi .label { color: var(--ink-500); font-size: 0.75rem;
              text-transform: uppercase; letter-spacing: 0.08em; }
.kpi .value { color: var(--ink-900); font-size: 1.6rem; font-weight: 700;
              font-family:'JetBrains Mono', ui-monospace, monospace; }
.kpi .target { color: var(--ink-500); font-size: 0.78rem; margin-top: 2px; }
.badge { display: inline-block; padding: 2px 8px; border-radius: 10px;
         font-size: 0.75rem; font-weight: 600; font-family:'JetBrains Mono', monospace; }
.b-pass { background: var(--ok-bg); color: var(--ok); }
.b-fail { background: var(--danger-bg); color: var(--danger); }
.b-review { background: var(--warn-bg); color: var(--warn); }
.b-dim { background: var(--ink-100); color: var(--ink-700); }
section[data-testid="stDataFrame"] { background: var(--surface); border-radius: 10px; }
[data-testid="stTabs"] [data-baseweb="tab"] { font-weight: 600; }
.stButton button { border: 1px solid var(--ink-300); background: var(--surface);
                   color: var(--ink-900); border-radius: 8px; font-weight: 600; }
.stButton button:hover { background: var(--ink-100); border-color: var(--ink-400); }
.stButton button[kind="primary"] { background: var(--ink-900); color: var(--surface); }
code, pre, .mono { font-family:'JetBrains Mono', ui-monospace, monospace; }
hr { border: none; border-top: 1px solid var(--ink-200); margin: 1rem 0; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)
from _shadcn import inject as _inject_shadcn
_inject_shadcn(st)


# ---------------------------------------------------------------------------
# Cached data access (one init per session; reuses the same SQLite the API uses)
# ---------------------------------------------------------------------------

@st.cache_resource
def _init_db() -> None:
    dbm.init_db(reset=False)


@st.cache_data(show_spinner=False)
def _records() -> dict[str, dict]:
    return dbm.all_source_records()


@st.cache_data(show_spinner=False)
def _pairs() -> list[dict]:
    return dbm.all_candidate_pairs()


@st.cache_data(show_spinner=False)
def _changes() -> list[dict]:
    return dbm.all_change_requests()


@st.cache_data(show_spinner=False)
def _rules() -> dict[str, dict]:
    return dbm.field_rules()


@st.cache_data(show_spinner=False)
def _pair_labels() -> dict[str, dict]:
    with (EVAL / "pair_labels.csv").open(encoding="utf-8") as f:
        return {r["pair_id"]: r for r in csv.DictReader(f)}


@st.cache_data(show_spinner=False)
def _change_labels() -> dict[str, dict]:
    with (EVAL / "change_request_labels.csv").open(encoding="utf-8") as f:
        return {r["change_request_id"]: r for r in csv.DictReader(f)}


_init_db()
records = _records()
pairs = _pairs()
changes = _changes()
rules = _rules()


# ---------------------------------------------------------------------------
# Run engine over everything (cached per data signature)
# ---------------------------------------------------------------------------

@st.cache_data(show_spinner="Scoring 160 candidate pairs...")
def run_linkage() -> list[dict]:
    out = []
    for p in pairs:
        a = records[p["record_a_id"]]
        b = records[p["record_b_id"]]
        feat = score_pair(a, b)
        rec = recommend(feat)
        out.append({
            "pair_id": p["pair_id"],
            "a": p["record_a_id"], "b": p["record_b_id"],
            "a_name": a["customer_name"], "b_name": b["customer_name"],
            "a_sys": a["source_system"], "b_sys": b["source_system"],
            "merge_score": feat.merge_score,
            "name_jaccard": feat.name_jaccard,
            "domain": feat.domain_match,
            "tax": feat.tax_id_match,
            "country": feat.country_match,
            "postcode": feat.postcode_match,
            "veto": feat.veto_flags or "",
            "recommendation": rec,
            "reason": p.get("candidate_reason", ""),
        })
    return out


@st.cache_data(show_spinner="Resolving 60 change requests...")
def run_changes() -> list[dict]:
    out = []
    for r in changes:
        decision = classify_change(r, rules)
        out.append({
            "change_request_id": r["change_request_id"],
            "source_record_id": r["source_record_id"],
            "field": r["requested_field"],
            "current": r["current_value"],
            "proposed": r["proposed_value"],
            "evidence": r["evidence_type"],
            "evidence_ref": r.get("evidence_reference", ""),
            "channel": r.get("request_channel", ""),
            "preferred_source": decision["preferred_source"],
            "is_sensitive": r["requested_field"] in {"legal_name", "country", "tax_identifier", "annual_value_usd"},
            "disposition": decision["disposition"],
            "rationale": decision["rationale"],
        })
    return out


linkage_rows = run_linkage()
change_rows = run_changes()
plabels = _pair_labels()
clabels = _change_labels()


# ---------------------------------------------------------------------------
# OLA scorecard (computed by the API module, as in scripts/verify_quality.py)
# ---------------------------------------------------------------------------

@st.cache_data(show_spinner="Computing the OLA scorecard...")
def compute_olas() -> list[dict]:
    api.run_linkage()
    api.run_changes()
    o1, o2, o3, o4, o5, o6, o7, o8 = api.verification().values()
    rows = [
        ("OLA-01 precision", o1,
         f"{o1['precision']:.3f}  (recall {o1['recall_reported']:.3f})"),
        ("OLA-02 holdout false-merges", o2,
         f"{len(o2['false_merges'])} / {o2['holdout_different_entity_pairs']}"),
        ("OLA-03 uncertain routing", o3,
         f"{len(o3['mis_routed_uncertain_pairs'])} mis-routed"),
        ("OLA-04 change evidence", o4,
         f"{o4['total'] - len(o4['missing_any_field'])} / {o4['total']}"),
        ("OLA-05 sensitive approval", o5,
         f"{o5['held_for_approval']} / {o5['sensitive_requests']}"),
        ("OLA-06 audit coverage", o6,
         f"{o6['pairs_covered']} pairs, {o6['changes_covered']} changes, "
         f"{len(o6['uncovered'])} uncovered"),
        ("OLA-07 DQ visibility", o7, f"{len(o7['report'])} sources reported"),
        ("OLA-08 written trail", o8, f"{len(o8['missing_artefacts'])} missing"),
    ]
    return [{"ola": name, "target": o["target"], "value": value, "pass": bool(o["pass"])}
            for name, o, value in rows]


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

st.title("Customer Master Data Quality")
st.caption("Senior FDE showcase · deterministic record linkage across CRM / BILLING / SUPPORT / CS_SPREADSHEET. "
           f"{len(records)} source records · {len(pairs)} labeled candidate pairs · {len(changes)} change requests.")

olas = compute_olas()
passing = sum(1 for o in olas if o["pass"])

cols = st.columns(4)
with cols[0]:
    st.markdown(
        f'<div class="kpi"><div class="label">OLA scorecard</div>'
        f'<div class="value">{passing} / {len(olas)}</div>'
        f'<div class="target">numeric thresholds</div></div>',
        unsafe_allow_html=True)
with cols[1]:
    auto_n = sum(1 for r in linkage_rows if r["recommendation"] == "AUTO_MERGE")
    st.markdown(
        f'<div class="kpi"><div class="label">Auto-merge recommendations</div>'
        f'<div class="value">{auto_n}</div>'
        f'<div class="target">out of {len(linkage_rows)} candidate pairs</div></div>',
        unsafe_allow_html=True)
with cols[2]:
    rev_n = sum(1 for r in linkage_rows if r["recommendation"] == "HUMAN_REVIEW")
    st.markdown(
        f'<div class="kpi"><div class="label">Routed to human review</div>'
        f'<div class="value">{rev_n}</div>'
        f'<div class="target">below merge threshold / soft veto</div></div>',
        unsafe_allow_html=True)
with cols[3]:
    held = sum(1 for d in change_rows if d["disposition"] == "HOLD_FOR_APPROVAL")
    st.markdown(
        f'<div class="kpi"><div class="label">Changes held for approval</div>'
        f'<div class="value">{held}</div>'
        f'<div class="target">of {len(change_rows)} requests; sensitive fields always held</div></div>',
        unsafe_allow_html=True)

st.markdown("<hr/>", unsafe_allow_html=True)

tab_scorecard, tab_linkage, tab_changes, tab_dq, tab_about = st.tabs([
    "OLA Scorecard", "Linkage Decisions", "Change Requests", "Data Quality", "About",
])


def _badge(ok: bool) -> str:
    return '<span class="badge b-pass">PASS</span>' if ok else '<span class="badge b-fail">FAIL</span>'


with tab_scorecard:
    st.subheader("Acceptance gate")
    st.caption("Every row is computed by the same code path as `scripts/verify_quality.py`. "
               "Gold labels in `evaluation/` are read only here and in the verify harness, "
               "never by the engine modules themselves.")
    rows = [{
        "OLA": o["ola"],
        "Target": o["target"],
        "Observed": o["value"],
        "Status": "PASS" if o["pass"] else "FAIL",
    } for o in olas]
    df = pd.DataFrame(rows)
    st.dataframe(df, width='stretch', hide_index=True)


with tab_linkage:
    st.subheader("Candidate pair decisions")
    filt = st.radio(
        "Filter", ["All", "AUTO_MERGE", "HUMAN_REVIEW", "NO_MATCH"],
        horizontal=True, label_visibility="collapsed",
    )
    rows = [{
        "pair": r["pair_id"],
        "A": f"{r['a_name']} [{r['a_sys']}]",
        "B": f"{r['b_name']} [{r['b_sys']}]",
        "score": r["merge_score"],
        "jaccard": round(r["name_jaccard"], 3),
        "domain": r["domain"], "tax": r["tax"],
        "country": r["country"], "postcode": r["postcode"],
        "veto": r["veto"] or "—",
        "decision": r["recommendation"],
        "gold": plabels.get(r["pair_id"], {}).get("gold_relationship", "—"),
        "split": plabels.get(r["pair_id"], {}).get("evaluation_split", "—"),
    } for r in linkage_rows]
    if filt != "All":
        rows = [r for r in rows if r["decision"] == filt]
    st.dataframe(pd.DataFrame(rows), width='stretch', hide_index=True, height=520)

    counts = Counter(r["recommendation"] for r in linkage_rows)
    st.caption(" · ".join(f"{k}: {v}" for k, v in sorted(counts.items())))


with tab_changes:
    st.subheader("Field-level change resolution")
    disp_filter = st.radio(
        "Disposition filter",
        ["All", "HOLD_FOR_APPROVAL", "ELIGIBLE_CONTROLLED_UPDATE",
         "INSUFFICIENT_EVIDENCE", "HUMAN_REVIEW"],
        horizontal=True, label_visibility="collapsed",
    )
    rows = [{
        "id": r["change_request_id"],
        "record": r["source_record_id"],
        "field": r["field"] + (" ⚠️" if r["is_sensitive"] else ""),
        "current": r["current"][:40] if r["current"] else "(blank)",
        "proposed": r["proposed"][:40],
        "evidence": r["evidence"],
        "preferred_source": r["preferred_source"],
        "disposition": r["disposition"],
        "rationale": r["rationale"],
        "gold": clabels.get(r["change_request_id"], {}).get("gold_disposition", "—"),
    } for r in change_rows]
    if disp_filter != "All":
        rows = [r for r in rows if r["disposition"] == disp_filter]
    st.dataframe(pd.DataFrame(rows), width='stretch', hide_index=True, height=520)

    counts = Counter(r["disposition"] for r in change_rows)
    st.caption(" · ".join(f"{k}: {v}" for k, v in sorted(counts.items()))
               + f" · sensitive fields: {', '.join(sorted(SENSITIVE_FIELDS))}")


with tab_dq:
    st.subheader("Missing fields by source system")
    counts: dict[tuple[str, str], int] = {}
    for r in records.values():
        for k, v in r.items():
            if k in ("source_record_id", "source_system", "source_customer_id",
                     "source_notes", "created_at", "updated_at", "record_owner"):
                continue
            if not (v or "").strip():
                counts[(r["source_system"], k)] = counts.get((r["source_system"], k), 0) + 1
    # pivot into matrix
    systems = sorted({s for s, _ in counts})
    fields = sorted({f for _, f in counts})
    matrix = []
    for f in fields:
        row = {"field": f}
        for s in systems:
            row[s] = counts.get((s, f), 0)
        matrix.append(row)
    st.dataframe(pd.DataFrame(matrix), width='stretch', hide_index=True)
    st.caption("Higher counts = more blank values in that source × field. Drives REQ-07 visibility OLA.")


with tab_about:
    st.markdown(
        """
### How this showcase works

1. **Discovery → Handoff** — nine-phase FDE pipeline, each phase gated by
   `skills/senior-fde-mvp/scripts/validate_spec.py`. See `STATE.md`,
   `BRD.md`, `SRD.md`, `uml/*.mmd`, `PLAN.md`.
2. **Linkage engine** — `mvp/linkage.py` scores each candidate pair with
   trigram Jaccard + hard-ID matches, then applies hard vetoes
   (tax/country/domain conflict → NO_MATCH) and a soft veto
   (postcode conflict without tax support → HUMAN_REVIEW).
3. **Change-request engine** — `mvp/changes.py` resolves evidence against
   `data/field_source_rules.csv`. Sensitive fields (legal_name, country,
   tax_identifier, annual_value_usd) are always held for steward approval.
4. **Verification** — `scripts/verify_quality.py` and this app read the
   same engine outputs and the same gold labels in `evaluation/`, so
   numbers never drift.

### Running headless

```
cd examples/customer-master-data-quality
PYTHONPATH=. python scripts/verify_quality.py
```

This writes `VERIFICATION.md` with [PASS] rows and exits non-zero if any
OLA fails.

### Running the FastAPI version

```
cd examples/customer-master-data-quality
pip install -r mvp/requirements.txt
PYTHONPATH=. uvicorn mvp.main:app --host 127.0.0.1 --port 8300
```

Then open http://127.0.0.1:8300/ for the static dashboard, or hit
`/api/v1/linkage/run`, `/api/v1/changes/run`, `/api/v1/verification`.
        """
    )
