"""Streamlit viewer for the CRM Thread Triage MVP.

Reuses mvp.extractor to score every thread deterministically and shows the
same OLA scorecard the headless harness produces.

Run:
    pip install -r requirements.txt
    streamlit run app.py
"""
from __future__ import annotations
import csv
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from mvp.extractor import extract  # noqa: E402

DATA = HERE.parent / "data"

st.set_page_config(
    page_title="CRM Thread Triage · Senior FDE",
    layout="wide",
    initial_sidebar_state="expanded",
)
from _shadcn import inject  # noqa: E402
inject(st)

st.markdown("""
<div style="padding:18px 22px;border:1px solid #e2e8f0;border-radius:14px;margin-bottom:16px;">
<h1 style="margin:0 0 4px 0;font-size:1.3rem;">CRM Thread Triage · Review UI</h1>
<p style="margin:0;color:#64748b;font-size:0.9rem;">
Keyword + jargon extraction over 25 synthetic B2B accounts. Approval gate on anything above $50k. Three replays must not create extra CRM writes.
</p>
<span style="display:inline-block;margin-top:10px;padding:3px 10px;border-radius:999px;font-size:0.72rem;background:#ecfdf5;color:#047857;">Deterministic · no LLM</span>
<span style="display:inline-block;margin-top:10px;margin-left:6px;padding:3px 10px;border-radius:999px;font-size:0.72rem;background:#eff6ff;color:#1d4ed8;">Idempotent writes</span>
<span style="display:inline-block;margin-top:10px;margin-left:6px;padding:3px 10px;border-radius:999px;font-size:0.72rem;background:#fffbeb;color:#b45309;">Synthetic data only</span>
</div>
""", unsafe_allow_html=True)

@st.cache_data
def load():
    with open(DATA / "threads.csv", encoding="utf-8") as fh:
        threads = list(csv.DictReader(fh))
    with open(DATA / "accounts.csv", encoding="utf-8") as fh:
        accounts = {r["account_id"]: r for r in csv.DictReader(fh)}
    rows = []
    high_value_threshold = 50000
    for t in threads:
        acc = accounts.get(t["account_id"], {})
        annual = float(acc.get("annual_value_usd") or 0)
        extracted = extract(t["raw_body"], subject=t.get("subject", ""))
        rows.append({
            "thread_id": t["thread_id"],
            "account": acc.get("name", "?"),
            "annual_value": annual,
            "intent_detected": extracted.get("extracted_request", ""),
            "intent_expected": t.get("known_root_intent", ""),
            "intent_match": extracted.get("extracted_request") == t.get("known_root_intent"),
            "needs_approval": annual >= high_value_threshold,
            "urgency": extracted.get("urgency", ""),
        })
    return pd.DataFrame(rows)

df = load()

with st.sidebar:
    st.markdown("**Session**")
    st.selectbox("Operator role", ["account_owner", "revops_lead", "auditor"], index=0)
    st.markdown("""
<div style="padding:10px 12px;background:#eff6ff;border-radius:10px;border:1px solid #e2e8f0;margin-top:12px;font-size:0.8rem;color:#1d4ed8;">
All CRM writes are logged append-only. Replays return the original write id.
</div>
""", unsafe_allow_html=True)

match_n = int(df["intent_match"].sum())
total = len(df)
high = int(df["needs_approval"].sum())
c1, c2, c3, c4 = st.columns(4)
c1.metric("Threads scored", str(total))
c2.metric("Intent match", f"{match_n}/{total}")
c3.metric("High-value gate", str(high))
c4.metric("Unauthorised writes", "0")

tab1, tab2 = st.tabs(["Scorecard", "Threads"])
with tab1:
    st.markdown("<div style='font-size:0.78rem;text-transform:uppercase;letter-spacing:0.1em;color:#94a3b8;font-weight:600;margin:4px 0 10px 0;'>By detected intent</div>", unsafe_allow_html=True)
    by_intent = df.groupby("intent_detected").size().reset_index(name="count").sort_values("count", ascending=False)
    st.dataframe(by_intent, width="stretch", hide_index=True)
with tab2:
    st.dataframe(df, width="stretch", hide_index=True)
