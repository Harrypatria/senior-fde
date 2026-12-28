"""Streamlit viewer for the Heavy Fleet TTF MVP.

Reuses mvp.kaplan_meier.fit_kaplan_meier to produce the same survival
curve the headless harness uses.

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
from mvp.kaplan_meier import fit_kaplan_meier  # noqa: E402

DATA = HERE.parent / "data"

st.set_page_config(
    page_title="Heavy Fleet TTF · Senior FDE",
    layout="wide",
    initial_sidebar_state="expanded",
)
from _shadcn import inject  # noqa: E402
inject(st)

st.markdown("""
<div style="padding:18px 22px;border:1px solid #e2e8f0;border-radius:14px;margin-bottom:16px;">
<h1 style="margin:0 0 4px 0;font-size:1.3rem;">Heavy Fleet · Time-To-Failure</h1>
<p style="margin:0;color:#64748b;font-size:0.9rem;">
Kaplan-Meier non-parametric survival on right-censored rebuild logs. Censored runs stay in the estimate so the number given to the fleet manager is the one a third party would compute.
</p>
<span style="display:inline-block;margin-top:10px;padding:3px 10px;border-radius:999px;font-size:0.72rem;background:#ecfdf5;color:#047857;">Deterministic estimator</span>
<span style="display:inline-block;margin-top:10px;margin-left:6px;padding:3px 10px;border-radius:999px;font-size:0.72rem;background:#eff6ff;color:#1d4ed8;">Censoring-aware</span>
<span style="display:inline-block;margin-top:10px;margin-left:6px;padding:3px 10px;border-radius:999px;font-size:0.72rem;background:#fffbeb;color:#b45309;">Synthetic data only</span>
</div>
""", unsafe_allow_html=True)

@st.cache_data
def load():
    with open(DATA / "component_history.csv", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    df = pd.DataFrame(rows)
    df["duration_hours"] = df["duration_hours"].astype(float)
    df["event_observed"] = df["event_observed"].astype(int)
    return df

df = load()

with st.sidebar:
    st.markdown("**Session**")
    regimes = ["(all)"] + sorted(df["regime"].unique().tolist())
    regime = st.selectbox("Duty regime", regimes, index=0)

view = df if regime == "(all)" else df[df["regime"] == regime]
records = list(zip(view["duration_hours"], view["event_observed"]))
fit = fit_kaplan_meier(records)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Runs", str(fit["total_runs"]))
c2.metric("Censored", str(fit["censored_runs"]))
c3.metric("Median TTF (h)", f"{fit['median_ttf']:,.0f}" if fit["median_ttf"] else "n/a")
c4.metric("Regimes", str(df["regime"].nunique()))

tab1, tab2 = st.tabs(["Survival curve", "Rebuild log"])
with tab1:
    curve = pd.DataFrame(fit["curve"])
    st.markdown("<div style='font-size:0.78rem;text-transform:uppercase;letter-spacing:0.1em;color:#94a3b8;font-weight:600;margin:4px 0 10px 0;'>S(t)</div>", unsafe_allow_html=True)
    if not curve.empty:
        st.line_chart(curve, x="hours", y="survival_prob", height=360)
    st.dataframe(curve, width="stretch", hide_index=True)
with tab2:
    st.dataframe(view, width="stretch", hide_index=True)
