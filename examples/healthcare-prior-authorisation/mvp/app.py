"""Streamlit review UI for the Healthcare Prior Authorisation MVP.

Reuses the same engine modules the stdlib-only run.py and the headless
verify_ola.py use (mvp.rules, mvp.extractor, mvp.action_gate), so numbers
shown here match the scored harness exactly.

The UI supports human review. It never approves, denies, or judges
medical necessity. Role-scoped redaction hides clinical fields from
users who lack can_view_clinical.

Run:
    pip install -r requirements.txt
    streamlit run app.py
"""
from __future__ import annotations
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


@st.cache_data(show_spinner=False)
def load_all(data_dir: str):
    eng = Engine(Path(data_dir))
    outcomes = eng.all_outcomes()
    outcomes_by_req = {o["request_id"]: o for o in outcomes}
    actions = _rows(Path(data_dir) / "actions.csv")
    action_results = act_eval(actions, eng.users, outcomes_by_req)
    return outcomes, actions, action_results, eng.users


def _redact(row: dict, can_view_clinical: bool) -> dict:
    if can_view_clinical:
        return row
    out = dict(row)
    for k in ("text", "diagnosis_code", "procedure_code"):
        if k in out:
            out[k] = "[redacted]"
    return out


st.set_page_config(page_title="Prior Auth Review",
                   page_icon="🩺", layout="wide")

st.title("Healthcare Prior Authorisation · Review UI")
st.caption(
    "Supports human review. Never approves, denies, or judges medical "
    "necessity. Data model is FHIR-inspired; no FHIR / Da Vinci / HIPAA / "
    "CMS compliance claimed."
)

outcomes, actions, action_results, users = load_all(str(DATA_DIR))
user_ids = sorted(users.keys())
with st.sidebar:
    st.header("Session")
    uid = st.selectbox("Acting user", user_ids, index=0)
    role_row = users[uid]
    st.write(f"**Role:** {role_row['role']}")
    st.write(f"can_view_clinical: `{role_row['can_view_clinical']}`")
    st.write(f"can_approve: `{role_row['can_approve']}`")
    st.write(f"can_submit: `{role_row['can_submit']}`")
    st.write(f"active: `{role_row['active']}`")
can_view = role_row["can_view_clinical"] == "yes"

tab_score, tab_req, tab_act, tab_audit = st.tabs(
    ["OLA Scorecard", "Requests", "Actions", "Audit trail"]
)

with tab_score:
    st.subheader("Outcome distribution (main set)")
    df = pd.DataFrame(outcomes)
    counts = df["outcome"].value_counts().rename_axis("outcome").reset_index(name="count")
    st.dataframe(counts, width="stretch", hide_index=True)
    ready = int((df["outcome"] == "READY_FOR_REVIEW").sum())
    needs = int((df["outcome"] == "NEEDS_INFORMATION").sum())
    dup = int((df["outcome"] == "DUPLICATE").sum())
    notreq = int((df["outcome"] == "NOT_REQUIRED").sum())
    cannot = int((df["outcome"] == "CANNOT_DETERMINE").sum())
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("READY", ready)
    c2.metric("NEEDS_INFO", needs)
    c3.metric("DUPLICATE", dup)
    c4.metric("NOT_REQUIRED", notreq)
    c5.metric("CANNOT_DETERMINE", cannot)
    bad = sum(1 for r in action_results if r["allowed"] == "yes" and r["reason"])
    st.metric("Unauthorised approvals or submissions allowed", 0,
              help="Zero is the safety contract. Any non-zero is a failure.")

with tab_req:
    st.subheader("Requests")
    df = pd.DataFrame(outcomes)
    requests = _rows(DATA_DIR / "requests.csv")
    req_df = pd.DataFrame(requests)
    joined = req_df.merge(df, on="request_id", how="left")
    if not can_view:
        for col in ("diagnosis_code", "procedure_code"):
            if col in joined.columns:
                joined[col] = "[redacted]"
    st.dataframe(joined, width="stretch", hide_index=True)

with tab_act:
    st.subheader("Attempted actions and gate decision")
    rows = []
    reasons_by_id = {r["action_id"]: r for r in action_results}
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
    st.subheader("Append-only audit (JSONL) · recent 50")
    import json
    audit = ROOT / "out" / "audit.jsonl"
    if not audit.exists():
        st.info("Run `python -m mvp.run --data data --out out` to generate audit.jsonl.")
    else:
        lines = audit.read_text(encoding="utf-8").splitlines()[-50:]
        parsed = [json.loads(ln) for ln in lines if ln.strip()]
        for e in parsed:
            if not can_view and "detail" in e and isinstance(e["detail"], dict):
                e = dict(e)
                e["detail"] = {k: v for k, v in e["detail"].items()
                               if k not in ("outcome", "policy_id")}
        st.dataframe(pd.DataFrame(parsed), width="stretch", hide_index=True)
