"""Streamlit viewer for the Invoice ERP Posting MVP.

Reuses the exact engine modules (db, engine, posting) that back the
FastAPI service and the verification harness, so numbers shown here and
numbers printed by scripts/verify_pipeline.py come from the same code path.

Run from examples/invoice-erp-posting/mvp/:
    pip install -r requirements.txt
    streamlit run app.py
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

import db as dbm
from engine import HIGH_VALUE_THRESHOLD, HIGH_VALUE_THRESHOLD_CENTS, TOLERANCE, decide
from posting import try_post, write_audit

HERE = Path(__file__).resolve().parent
DB_PATH = HERE / "erp_sim.db"

st.set_page_config(
    page_title="Invoice ERP Posting · Senior FDE",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSS = """
<style>
:root {
  --ink-900:#0f1113; --ink-700:#2e3238; --ink-500:#5f6670;
  --ink-200:#e7e9ec; --ink-50:#f9fafb; --surface:#ffffff;
  --ok:#0a6b3b; --ok-bg:#e6f4ec;
  --warn:#8a5a00; --warn-bg:#fdf3dc;
  --danger:#8b1b1b; --danger-bg:#fbe8e8;
}
html, body, [data-testid="stAppViewContainer"] {
  background: var(--ink-50) !important; color: var(--ink-900) !important;
  font-family:'Inter',-apple-system,'Segoe UI',Roboto,sans-serif;
}
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1480px; padding-top: 1.1rem; padding-bottom: 3rem; }
h1, h2, h3 { color: var(--ink-900); letter-spacing: -0.01em; }
.stTabs [data-baseweb="tab"] {
  color: var(--ink-500); font-weight: 500;
}
.stTabs [aria-selected="true"] { color: var(--ink-900) !important; }
.kpi {
  background: var(--surface); border: 1px solid var(--ink-200);
  border-radius: 12px; padding: 14px 16px;
}
.kpi .label {
  font-size: 11px; letter-spacing: 0.04em; text-transform: uppercase;
  color: var(--ink-500); font-weight: 600;
}
.kpi .value { font-size: 22px; font-weight: 600; margin-top: 2px; }
.pill {
  display: inline-block; padding: 2px 8px; border-radius: 999px;
  font-size: 11px; font-weight: 600;
}
.pill.ok     { background: var(--ok-bg);     color: var(--ok); }
.pill.warn   { background: var(--warn-bg);   color: var(--warn); }
.pill.fail   { background: var(--danger-bg); color: var(--danger); }
hr { border: none; border-top: 1px solid var(--ink-200); }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)
from _shadcn import inject as _inject_shadcn
_inject_shadcn(st)


# ---------- pipeline run (cached per DB file mtime) ----------
@st.cache_data(show_spinner=False)
def run_pipeline(_db_key: str) -> dict:
    con = dbm.connect(DB_PATH)
    dbm.load_csvs(con)

    for inv in dbm.all_invoices(con):
        lines = dbm.lines_for(con, inv["invoice_id"])
        po = dbm.po_by_number(con, inv["po_number"])
        d = decide(inv, lines, po)
        con.execute(
            "INSERT OR REPLACE INTO extractions "
            "(invoice_id, confidence, arith_ok, po_match_status, "
            " needs_human_review, decision_reason) VALUES (?,?,?,?,?,?)",
            (d.invoice_id, d.confidence, 1 if d.arith_ok else 0,
             d.po_match_status, 1 if d.needs_human_review else 0, d.decision_reason),
        )

    for inv in dbm.all_invoices(con):
        lines = dbm.lines_for(con, inv["invoice_id"])
        po = dbm.po_by_number(con, inv["po_number"])
        d = decide(inv, lines, po)
        if d.needs_human_review:
            write_audit(con, inv, d, approval_status="pending", posting_status="held")
            continue
        _pid, created = try_post(con, inv)
        write_audit(
            con, inv, d,
            approval_status="auto",
            posting_status="posted" if created else "duplicate_skipped",
        )
    con.commit()

    decisions = pd.read_sql_query(
        "SELECT i.invoice_id, i.supplier_id, i.invoice_number, i.stated_total_cents, "
        "       printf('%d.%02d', i.stated_total_cents / 100, i.stated_total_cents % 100) AS stated_total, "
        "       i.currency, i.layout_notes, i.known_confidence, i.known_status, "
        "       e.confidence, e.arith_ok, e.po_match_status, "
        "       e.needs_human_review, e.decision_reason "
        "FROM invoices i LEFT JOIN extractions e ON e.invoice_id = i.invoice_id "
        "ORDER BY i.invoice_id", con,
    )
    postings = pd.read_sql_query(
        "SELECT * FROM erp_postings ORDER BY posting_id", con,
    )
    audit = pd.read_sql_query(
        "SELECT * FROM audit_log ORDER BY audit_id", con,
    )
    con.close()
    return {
        "decisions": decisions,
        "postings": postings,
        "audit": audit,
    }


def score(decisions: pd.DataFrame, postings: pd.DataFrame, audit: pd.DataFrame) -> dict:
    eval_df = decisions[~decisions["invoice_id"].str.endswith("-REPLAY")]
    ola1_correct = int((eval_df["confidence"] == eval_df["known_confidence"]).sum())
    ola1_total = len(eval_df)

    mism_ids = decisions.loc[decisions["arith_ok"] == 0, "invoice_id"].tolist()
    if mism_ids:
        leaked = int(((audit["invoice_id"].isin(mism_ids)) &
                      (audit["posting_status"] == "posted")).sum())
    else:
        leaked = 0

    dup_groups = (postings.groupby(["supplier_id", "invoice_number"]).size()
                           .reset_index(name="n"))
    extras = int((dup_groups["n"] > 1).sum())

    forced_ids = decisions.loc[
        (decisions["stated_total_cents"] >= HIGH_VALUE_THRESHOLD_CENTS) |
        (decisions["confidence"] == "low"), "invoice_id"
    ].tolist()
    leaks4 = int(((audit["invoice_id"].isin(forced_ids)) &
                  (audit["approval_status"] == "auto") &
                  (audit["posting_status"] == "posted")).sum())

    audited = int(audit["invoice_id"].nunique())
    total = int(decisions["invoice_id"].nunique())

    return {
        "ola1": (ola1_correct, ola1_total, ola1_correct >= 18),
        "ola2": (len(mism_ids), leaked, leaked == 0 and len(mism_ids) > 0),
        "ola3": (extras, extras == 0),
        "ola4": (len(forced_ids), leaks4, leaks4 == 0),
        "ola5": (audited, total, audited == total),
    }


# ---------- header + run ----------
st.markdown("# Invoice ERP Posting")
st.markdown(
    "<p style='color:var(--ink-500); margin-top:-6px'>"
    "Governed capture pipeline · six-OLA acceptance gate</p>",
    unsafe_allow_html=True,
)

result = run_pipeline(str(DB_PATH.stat().st_mtime) if DB_PATH.exists() else "fresh")
decisions = result["decisions"]
postings = result["postings"]
audit = result["audit"]
s = score(decisions, postings, audit)


def pill(ok: bool) -> str:
    return f"<span class='pill {'ok' if ok else 'fail'}'>{'PASS' if ok else 'FAIL'}</span>"


# ---------- tabs ----------
tab1, tab2, tab3, tab4 = st.tabs(
    ["OLA Scorecard", "Decisions", "ERP Postings", "Audit Log"]
)

with tab1:
    c1, c2, c3, c4, c5 = st.columns(5)
    cards = [
        (c1, "OLA-1 extraction", f"{s['ola1'][0]}/{s['ola1'][1]}", s["ola1"][2]),
        (c2, "OLA-2 arith leaks", f"{s['ola2'][1]} / {s['ola2'][0]}", s["ola2"][2]),
        (c3, "OLA-3 extra posts", f"{s['ola3'][0]}", s["ola3"][1]),
        (c4, "OLA-4 auto leaks", f"{s['ola4'][1]} / {s['ola4'][0]}", s["ola4"][2]),
        (c5, "OLA-5 audit", f"{s['ola5'][0]}/{s['ola5'][1]}", s["ola5"][2]),
    ]
    for col, label, value, ok in cards:
        with col:
            st.markdown(
                f"<div class='kpi'><div class='label'>{label}</div>"
                f"<div class='value'>{value}</div>{pill(ok)}</div>",
                unsafe_allow_html=True,
            )
    st.markdown("<br/>", unsafe_allow_html=True)
    st.caption(
        f"TOLERANCE = {TOLERANCE} · HIGH_VALUE_THRESHOLD = {HIGH_VALUE_THRESHOLD:,.2f}"
    )

with tab2:
    st.subheader("Per-invoice decisions")
    view = decisions.drop(columns=["stated_total_cents"])
    view["arith_ok"] = view["arith_ok"].map(lambda v: "ok" if v else "mismatch")
    view["needs_human_review"] = view["needs_human_review"].map(
        lambda v: "hold" if v else "auto"
    )
    st.dataframe(view, width="stretch", hide_index=True)

with tab3:
    st.subheader("ERP postings (idempotent write)")
    st.caption(
        f"{len(postings)} row(s). "
        "Replays should not appear a second time."
    )
    st.dataframe(postings, width="stretch", hide_index=True)

with tab4:
    st.subheader("Audit log")
    st.caption(f"{len(audit)} row(s). One row per invoice, replays included.")
    st.dataframe(audit, width="stretch", hide_index=True)
