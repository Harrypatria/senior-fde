"""Telco Churn Retention - review UI (read-only).

Runs: streamlit run examples/telco-churn-retention/mvp/app.py
Shows the OLA scorecard, call list, excluded customers, service queue, and
model card. Read-only; stays inside the mvp output boundary.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from _shadcn import inject as _inject_shadcn

st.set_page_config(
    page_title="Telco Churn Retention - Review UI",
    page_icon="📞",
    layout="wide",
)
_CSS = """
<style>
.block-container { padding-top: 1.4rem; max-width: 1100px; }
h1 { font-size: 1.35rem !important; margin-bottom: 0.2rem !important; }
.kpi { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.85rem; margin: 0.9rem 0 1.2rem; }
.kpi-card { background: #fff; border: 1px solid #e4e4e7; border-radius: 10px; padding: 0.75rem 0.95rem; }
.kpi-label { color: #71717a; font-size: 0.78rem; letter-spacing: 0.02em; text-transform: uppercase; }
.kpi-value { color: #18181b; font-size: 1.35rem; font-weight: 600; font-variant-numeric: tabular-nums; }
.note { background: #fef3c7; border-left: 4px solid #d97706; padding: 0.55rem 0.8rem; border-radius: 8px; font-size: 0.92rem; }
.pass { color: #15803d; font-weight: 600; }
.fail { color: #b91c1c; font-weight: 600; }
</style>
"""
st.markdown(_CSS, unsafe_allow_html=True)
_inject_shadcn(st)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "mvp" / "out"
VER = ROOT / "VERIFICATION.md"


@st.cache_data
def _load():
    if not OUT.exists():
        return None
    return {
        "call_list": pd.read_csv(OUT / "call_list.csv"),
        "excluded": pd.read_csv(OUT / "excluded_customers.csv"),
        "queue": pd.read_csv(OUT / "service_action_queue.csv"),
        "manifest": json.loads((OUT / "run_manifest.json").read_text(encoding="utf-8")),
        "model_card": (OUT / "model_card.md").read_text(encoding="utf-8"),
        "verification": VER.read_text(encoding="utf-8") if VER.exists() else "",
    }


data = _load()
st.title("Telco Churn Retention - Review UI")
st.markdown(
    "<p class='note'>Synthetic benchmark. No real operator or customer represented. "
    "MYR is illustrative. This UI is for human review only - it never approves, "
    "denies, or sends a contact.</p>",
    unsafe_allow_html=True,
)

if data is None:
    st.info("Run `python -m examples.telco-churn-retention.mvp.run` first.")
    st.stop()

cl = data["call_list"]
ex = data["excluded"]
q = data["queue"]
m = data["manifest"]

spent = (
    float((cl["offer_cost_myr"] + cl["contact_cost_myr"]).sum()) if not cl.empty else 0.0
)

st.markdown(
    f"""
    <div class='kpi'>
      <div class='kpi-card'><div class='kpi-label'>Contacts</div><div class='kpi-value'>{len(cl)}</div></div>
      <div class='kpi-card'><div class='kpi-label'>Spent (MYR)</div><div class='kpi-value'>{spent:,.0f} / {m['budget_myr']:,.0f}</div></div>
      <div class='kpi-card'><div class='kpi-label'>Excluded</div><div class='kpi-value'>{len(ex)}</div></div>
      <div class='kpi-card'><div class='kpi-label'>Service queue</div><div class='kpi-value'>{len(q)}</div></div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["OLA Scorecard", "Call List", "Excluded", "Service Queue", "Model Card"]
)

with tab1:
    st.markdown("### OLA Scorecard")
    st.markdown(f"- AUC on time-held split: **{m['metrics']['auc']:.3f}** (target >= 0.55)")
    st.markdown(f"- Brier calibration: **{m['metrics']['brier']:.3f}**")
    st.markdown(f"- Budget spent: **MYR {spent:,.2f}** of MYR {m['budget_myr']:,.0f}")
    st.markdown(f"- Random seed: `{m['random_seed']}`, sklearn `{m['sklearn_version']}`")
    st.divider()
    st.markdown("#### Full verification")
    st.code(data["verification"] or "run scripts/verify_ola.py", language="markdown")

with tab2:
    st.markdown("### Call list")
    if cl.empty:
        st.markdown(
            "**0 contacts selected.** Expected net contribution is negative for "
            "every (customer, offer) pair under the strict policy "
            "`expected_net > 0`. This is the honest outcome when uplift and "
            "margin do not clear offer + contact cost. Review `decision_report.html` "
            "for the reason distribution."
        )
    else:
        st.dataframe(cl, width="stretch", hide_index=True)

with tab3:
    st.markdown("### Excluded customers")
    st.markdown(f"**{len(ex)}** customers excluded by policy (consent, vulnerability, open complaint).")
    st.dataframe(ex.head(100), width="stretch", hide_index=True)
    reasons = (
        ex["reason_code"].str.split("|").explode().value_counts().rename("count")
    )
    st.markdown("#### Reason mix")
    st.dataframe(reasons.to_frame(), width="stretch")

with tab4:
    st.markdown("### Service action queue")
    st.markdown(f"**{len(q)}** customers routed to service remediation (network outage >= 100 min).")
    st.dataframe(q, width="stretch", hide_index=True)

with tab5:
    st.markdown("### Model Card")
    st.markdown(data["model_card"])
