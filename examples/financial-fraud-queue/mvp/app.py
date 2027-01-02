"""Read-only review viewer for the fraud investigation queue."""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
import streamlit as st
from _shadcn import inject as _inject_shadcn

st.set_page_config(
    page_title="Fraud Investigation Queue",
    page_icon="search",
    layout="wide",
)

CSS = """<style>
.kpi {background:#fafafa;border:1px solid #e5e5e5;border-radius:12px;padding:14px 18px;margin-bottom:8px;}
.kpi-label {color:#737373;font-size:0.8rem;text-transform:uppercase;letter-spacing:0.04em;}
.kpi-value {font-family:ui-monospace,Menlo,Consolas,monospace;font-size:1.55rem;color:#0a0a0a;margin-top:2px;}
</style>"""
st.markdown(CSS, unsafe_allow_html=True)
_inject_shadcn(st)

OUT = Path(__file__).resolve().parent / "out"


@st.cache_data
def _queue():
    return pd.read_csv(OUT / "investigation_queue.csv")


@st.cache_data
def _summary():
    return pd.read_csv(OUT / "not_selected_summary.csv")


@st.cache_data
def _manifest():
    return json.loads((OUT / "run_manifest.json").read_text(encoding="utf-8"))


@st.cache_data
def _card():
    return (OUT / "model_card.md").read_text(encoding="utf-8")


st.markdown("### Fraud investigation queue - Nov 2025")
st.caption("Synthetic benchmark. Human review only. No automatic customer action.")

queue = _queue()
summary = _summary()
manifest = _manifest()
metrics = manifest["metrics"]

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"<div class='kpi'><div class='kpi-label'>Queue size</div>"
                f"<div class='kpi-value'>{len(queue)} / 180</div></div>", unsafe_allow_html=True)
with c2:
    st.markdown(f"<div class='kpi'><div class='kpi-label'>ROC-AUC (Oct 2025)</div>"
                f"<div class='kpi-value'>{metrics['roc_auc']:.3f}</div></div>", unsafe_allow_html=True)
with c3:
    st.markdown(f"<div class='kpi'><div class='kpi-label'>PR-AUC (Oct 2025)</div>"
                f"<div class='kpi-value'>{metrics['pr_auc']:.3f}</div></div>", unsafe_allow_html=True)
with c4:
    total_net = float(queue["expected_net_value_myr"].sum())
    st.markdown(f"<div class='kpi'><div class='kpi-label'>Expected net value</div>"
                f"<div class='kpi-value'>MYR {total_net:,.0f}</div></div>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["Queue", "Not selected", "Model card", "Manifest"])

with tab1:
    st.caption("Ranked by expected net value. Reason codes grounded in transaction evidence.")
    st.dataframe(queue, width="stretch", hide_index=True)

with tab2:
    st.caption("Aggregate view of unselected volume and capacity budget.")
    st.dataframe(summary, width="stretch", hide_index=True)

with tab3:
    st.markdown(_card())

with tab4:
    st.json(manifest, expanded=False)
