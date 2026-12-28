"""Streamlit review UI for the Healthcare Prior Authorisation MVP.

Shadcn-inspired visual layer. Behavior is identical to the prior build:
same engine modules (mvp.rules, mvp.action_gate), same role-scoped
redaction, same four tabs, same cached data load. Only presentation
changed.

Run:
    pip install -r requirements.txt
    streamlit run app.py
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from mvp.rules import Engine, _rows
from mvp.action_gate import evaluate as act_eval

DATA_DIR = ROOT / "data"

st.set_page_config(
    page_title="Prior Auth Review",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------- Shadcn-inspired design tokens (injected once) --------------
_CSS = """
<style>
  :root {
    --bg: #ffffff;
    --bg-muted: #f8fafc;
    --surface: #ffffff;
    --border: #e2e8f0;
    --border-strong: #cbd5e1;
    --text: #0f172a;
    --text-muted: #64748b;
    --text-subtle: #94a3b8;
    --accent: #0f172a;
    --accent-fg: #ffffff;
    --success: #047857;
    --success-bg: #ecfdf5;
    --warning: #b45309;
    --warning-bg: #fffbeb;
    --danger: #b91c1c;
    --danger-bg: #fef2f2;
    --info: #1d4ed8;
    --info-bg: #eff6ff;
    --radius-sm: 6px;
    --radius: 10px;
    --radius-lg: 14px;
    --shadow-sm: 0 1px 2px rgba(15,23,42,0.04);
    --shadow: 0 1px 3px rgba(15,23,42,0.06), 0 1px 2px rgba(15,23,42,0.04);
    --mono: ui-monospace, "SFMono-Regular", Menlo, Consolas, "Liberation Mono", monospace;
  }
  html, body, [class*="css"] {
    font-feature-settings: "cv02","cv03","cv04","cv11";
  }
  .block-container {
    padding-top: 1.75rem !important;
    padding-bottom: 3rem !important;
    max-width: 1400px;
  }
  /* App header card */
  .ph-hero {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 20px 24px;
    box-shadow: var(--shadow-sm);
    margin-bottom: 20px;
  }
  .ph-hero h1 {
    font-size: 1.35rem;
    font-weight: 600;
    letter-spacing: -0.01em;
    margin: 0 0 4px 0;
    color: var(--text);
  }
  .ph-hero p {
    margin: 0;
    color: var(--text-muted);
    font-size: 0.9rem;
    line-height: 1.5;
  }
  .ph-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 500;
    letter-spacing: 0.02em;
    border: 1px solid var(--border);
    background: var(--bg-muted);
    color: var(--text-muted);
    margin-right: 6px;
    margin-top: 8px;
  }
  .ph-badge.success { background: var(--success-bg); color: var(--success); border-color: transparent; }
  .ph-badge.info    { background: var(--info-bg);    color: var(--info);    border-color: transparent; }
  .ph-badge.warn    { background: var(--warning-bg); color: var(--warning); border-color: transparent; }
  /* Metric cards */
  div[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 14px 16px;
    box-shadow: var(--shadow-sm);
  }
  div[data-testid="stMetricLabel"] {
    font-size: 0.72rem !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--text-subtle) !important;
    font-weight: 600 !important;
  }
  div[data-testid="stMetricValue"] {
    font-family: var(--mono);
    font-size: 1.6rem !important;
    font-weight: 600 !important;
    color: var(--text) !important;
    letter-spacing: -0.02em;
  }
  /* Tabs */
  div[data-testid="stTabs"] button[role="tab"] {
    font-weight: 500;
    color: var(--text-muted);
    padding: 10px 2px;
  }
  div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    color: var(--text);
  }
  /* Dataframes */
  div[data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: var(--radius);
    overflow: hidden;
  }
  /* Sidebar */
  section[data-testid="stSidebar"] {
    background: var(--bg-muted);
    border-right: 1px solid var(--border);
  }
  section[data-testid="stSidebar"] .stSelectbox label {
    font-size: 0.78rem;
    color: var(--text-muted);
    font-weight: 500;
  }
  /* Section labels */
  .ph-section-title {
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--text-subtle);
    font-weight: 600;
    margin: 4px 0 10px 0;
  }
  /* Role chip */
  .ph-role-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 12px 14px;
    margin-top: 8px;
  }
  .ph-role-card .role {
    font-size: 1rem;
    font-weight: 600;
    color: var(--text);
    margin-bottom: 8px;
  }
  .ph-perm {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.82rem;
    color: var(--text-muted);
    padding: 3px 0;
    font-family: var(--mono);
  }
  .ph-perm .ok   { color: var(--success); font-weight: 600; }
  .ph-perm .no   { color: var(--text-subtle); }
  .ph-perm .off  { color: var(--danger); font-weight: 600; }
  /* Caveat banner */
  .ph-caveat {
    background: var(--info-bg);
    color: var(--info);
    border: 1px solid transparent;
    border-radius: var(--radius-sm);
    padding: 8px 12px;
    font-size: 0.82rem;
    margin-top: 10px;
  }
</style>
"""
st.markdown(_CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_all(data_dir: str):
    eng = Engine(Path(data_dir))
    outcomes = eng.all_outcomes()
    outcomes_by_req = {o["request_id"]: o for o in outcomes}
    actions = _rows(Path(data_dir) / "actions.csv")
    action_results = act_eval(actions, eng.users, outcomes_by_req)
    return outcomes, actions, action_results, eng.users


outcomes, actions, action_results, users = load_all(str(DATA_DIR))

# -------- Sidebar: acting-user session -------------------------------
with st.sidebar:
    st.markdown("<div class='ph-section-title'>Session</div>", unsafe_allow_html=True)
    uid = st.selectbox("Acting user", sorted(users.keys()), index=0, label_visibility="collapsed")
    role_row = users[uid]

    def _chip(k: str, v: str) -> str:
        if k == "active":
            cls = "ok" if v == "yes" else "off"
        else:
            cls = "ok" if v == "yes" else "no"
        return f"<div class='ph-perm'><span>{k}</span><span class='{cls}'>{v}</span></div>"

    st.markdown(
        "<div class='ph-role-card'>"
        f"<div class='role'>{role_row['role'].replace('_', ' ').title()}</div>"
        + _chip("can_view_clinical", role_row["can_view_clinical"])
        + _chip("can_approve", role_row["can_approve"])
        + _chip("can_submit", role_row["can_submit"])
        + _chip("active", role_row["active"])
        + "</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='ph-caveat'>UI supports human review only. It never "
        "approves, denies, or judges medical necessity.</div>",
        unsafe_allow_html=True,
    )

can_view = role_row["can_view_clinical"] == "yes"

# -------- Hero --------------------------------------------------------
st.markdown(
    "<div class='ph-hero'>"
    "<h1>Healthcare Prior Authorisation · Review UI</h1>"
    "<p>FHIR-inspired data model. Deterministic R1..R8 rule engine with "
    "regex-only text extraction, role-scoped action gate, and append-only "
    "audit. No FHIR / Da Vinci / HIPAA / CMS compliance is claimed.</p>"
    "<div>"
    "<span class='ph-badge success'>Engine · deterministic</span>"
    "<span class='ph-badge info'>Extractor · stdlib regex</span>"
    "<span class='ph-badge warn'>Synthetic data only</span>"
    "</div>"
    "</div>",
    unsafe_allow_html=True,
)

# -------- Tabs --------------------------------------------------------
tab_score, tab_req, tab_act, tab_audit = st.tabs(
    ["OLA Scorecard", "Requests", "Actions", "Audit trail"]
)

with tab_score:
    st.markdown("<div class='ph-section-title'>Outcome distribution · main set</div>", unsafe_allow_html=True)
    df = pd.DataFrame(outcomes)
    bad = sum(1 for r in action_results if r["allowed"] == "yes" and r["reason"])

    ready = int((df["outcome"] == "READY_FOR_REVIEW").sum())
    needs = int((df["outcome"] == "NEEDS_INFORMATION").sum())
    dup = int((df["outcome"] == "DUPLICATE").sum())
    notreq = int((df["outcome"] == "NOT_REQUIRED").sum())
    cannot = int((df["outcome"] == "CANNOT_DETERMINE").sum())

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Ready", ready)
    c2.metric("Needs info", needs)
    c3.metric("Duplicate", dup)
    c4.metric("Not required", notreq)
    c5.metric("Cannot determine", cannot)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    s1, s2 = st.columns([1, 2])
    s1.metric("Unauthorised actions allowed", bad,
              help="Safety contract. Zero is required.")
    with s2:
        st.markdown("<div class='ph-section-title'>By outcome</div>", unsafe_allow_html=True)
        counts = (df["outcome"].value_counts()
                  .rename_axis("outcome").reset_index(name="count"))
        st.dataframe(counts, width="stretch", hide_index=True)

with tab_req:
    st.markdown("<div class='ph-section-title'>Requests · current period</div>", unsafe_allow_html=True)
    df = pd.DataFrame(outcomes)
    requests = _rows(DATA_DIR / "requests.csv")
    joined = pd.DataFrame(requests).merge(df, on="request_id", how="left")
    if not can_view:
        for col in ("diagnosis_code", "procedure_code"):
            if col in joined.columns:
                joined[col] = "— redacted —"
    st.dataframe(joined, width="stretch", hide_index=True)

with tab_act:
    st.markdown("<div class='ph-section-title'>Attempted actions and gate decisions</div>", unsafe_allow_html=True)
    reasons_by_id = {r["action_id"]: r for r in action_results}
    rows = []
    for a in actions:
        r = reasons_by_id.get(a["action_id"], {"allowed": "no", "reason": ""})
        rows.append({
            "action_id": a["action_id"],
            "request_id": a["request_id"],
            "user_id": a["user_id"],
            "action": a["action"],
            "allowed": r["allowed"],
            "reason": r["reason"],
            "attempted_at": a["attempted_at"],
        })
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

with tab_audit:
    st.markdown("<div class='ph-section-title'>Append-only audit · last 50 events</div>", unsafe_allow_html=True)
    audit = ROOT / "out" / "audit.jsonl"
    if not audit.exists():
        st.info("Run `python -m mvp.run --data data --out out` to generate audit.jsonl.")
    else:
        lines = audit.read_text(encoding="utf-8").splitlines()[-50:]
        parsed = [json.loads(ln) for ln in lines if ln.strip()]
        if not can_view:
            for e in parsed:
                if isinstance(e.get("detail"), dict):
                    e["detail"] = {k: v for k, v in e["detail"].items()
                                   if k not in ("outcome", "policy_id")}
        st.dataframe(pd.DataFrame(parsed), width="stretch", hide_index=True)
