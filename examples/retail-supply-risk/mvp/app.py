"""Streamlit viewer for the Retail Supply Risk MVP.

Reuses mvp.lead_time.fit_lead_times so the p50/p90 shown here match the
headless harness exactly. Censored POs (cancelled, partial) stay in the
estimate.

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
from mvp.lead_time import fit_lead_times  # noqa: E402

DATA = HERE.parent / "data"

st.set_page_config(
    page_title="Retail Supply Risk · Senior FDE",
    layout="wide",
    initial_sidebar_state="expanded",
)
from _shadcn import inject  # noqa: E402
inject(st)

st.markdown("""
<div style="padding:18px 22px;border:1px solid #e2e8f0;border-radius:14px;margin-bottom:16px;">
<h1 style="margin:0 0 4px 0;font-size:1.3rem;">Retail Supply Risk</h1>
<p style="margin:0;color:#64748b;font-size:0.9rem;">
Multi-node grocery allocation under promotions. Kaplan-Meier on right-censored PO lead times: cancelled and partial orders stay in the estimate rather than being dropped.
</p>
<span style="display:inline-block;margin-top:10px;padding:3px 10px;border-radius:999px;font-size:0.72rem;background:#ecfdf5;color:#047857;">Censoring-aware p50/p90</span>
<span style="display:inline-block;margin-top:10px;margin-left:6px;padding:3px 10px;border-radius:999px;font-size:0.72rem;background:#eff6ff;color:#1d4ed8;">Per supplier lane</span>
<span style="display:inline-block;margin-top:10px;margin-left:6px;padding:3px 10px;border-radius:999px;font-size:0.72rem;background:#fffbeb;color:#b45309;">Synthetic data only</span>
</div>
""", unsafe_allow_html=True)

@st.cache_data
def load():
    with open(DATA / "lead_time_history.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    with open(DATA / "nodes.csv", encoding="utf-8") as fh:
        nodes = list(csv.DictReader(fh))
    df = pd.DataFrame(rows)
    df["lead_days"] = df["lead_days"].astype(float)
    df["event_observed"] = df["event_observed"].astype(int)
    nf = pd.DataFrame(nodes)
    return df, nf

df, nodes = load()

with st.sidebar:
    st.markdown("**Session**")
    lanes = ["(all)"] + sorted(df["supplier_lane"].unique().tolist())
    lane = st.selectbox("Supplier lane", lanes, index=0)

view = df if lane == "(all)" else df[df["supplier_lane"] == lane]
fit = fit_lead_times(list(zip(view["lead_days"], view["event_observed"])))

c1, c2, c3, c4 = st.columns(4)
c1.metric("POs", f"{fit['n_observed'] + fit['n_censored']}")
c2.metric("Censored share", f"{fit['censored_share']*100:.0f}%")
c3.metric("p50 lead (days)", f"{fit['p50']:.1f}" if fit["p50"] is not None else "n/a")
c4.metric("p90 lead (days)", f"{fit['p90']:.1f}" if fit["p90"] is not None else "n/a")

tab1, tab2, tab3 = st.tabs(["Survival curve", "Lead-time history", "Nodes"])
with tab1:
    curve = pd.DataFrame(fit["curve"])
    st.markdown("<div style='font-size:0.78rem;text-transform:uppercase;letter-spacing:0.1em;color:#94a3b8;font-weight:600;margin:4px 0 10px 0;'>S(t) by day</div>", unsafe_allow_html=True)
    if not curve.empty:
        st.line_chart(curve, x="days", y="survival", height=360)
    st.dataframe(curve, width="stretch", hide_index=True)
with tab2:
    st.dataframe(view, width="stretch", hide_index=True)
with tab3:
    st.dataframe(nodes, width="stretch", hide_index=True)
