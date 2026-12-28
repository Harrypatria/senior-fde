"""Shadcn-inspired design tokens for the Streamlit viewer.

Inject once right after st.set_page_config:

    from _shadcn import inject
    inject(st)
"""
CSS = """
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
  html, body, [class*="css"] { font-feature-settings: "cv02","cv03","cv04","cv11"; }
  .block-container { padding-top: 1.75rem !important; padding-bottom: 3rem !important; max-width: 1400px; }
  div[data-testid="stMetric"] {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 14px 16px; box-shadow: var(--shadow-sm);
  }
  div[data-testid="stMetricLabel"] {
    font-size: 0.72rem !important; text-transform: uppercase; letter-spacing: 0.08em;
    color: var(--text-subtle) !important; font-weight: 600 !important;
  }
  div[data-testid="stMetricValue"] {
    font-family: var(--mono); font-size: 1.6rem !important; font-weight: 600 !important;
    color: var(--text) !important; letter-spacing: -0.02em;
  }
  div[data-testid="stTabs"] button[role="tab"] { font-weight: 500; color: var(--text-muted); padding: 10px 2px; }
  div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color: var(--text); }
  div[data-testid="stDataFrame"] {
    border: 1px solid var(--border); border-radius: var(--radius); overflow: hidden;
  }
  section[data-testid="stSidebar"] { background: var(--bg-muted); border-right: 1px solid var(--border); }
  h1, h2, h3 { letter-spacing: -0.01em; }
  h1 { font-size: 1.5rem !important; font-weight: 600 !important; }
  h2 { font-size: 1.15rem !important; font-weight: 600 !important; color: var(--text); }
  h3 { font-size: 0.95rem !important; font-weight: 600 !important; color: var(--text-muted); }
  .stButton > button {
    border-radius: var(--radius); border: 1px solid var(--border);
    background: var(--surface); color: var(--text); font-weight: 500;
    padding: 6px 14px; transition: all 0.12s ease;
  }
  .stButton > button:hover { border-color: var(--border-strong); background: var(--bg-muted); }
  .stButton > button[kind="primary"] { background: var(--accent); color: var(--accent-fg); border-color: var(--accent); }
  div[data-baseweb="select"] > div, .stTextInput input, .stNumberInput input {
    border-radius: var(--radius-sm) !important; border-color: var(--border) !important;
  }
</style>
"""

def inject(st):
    st.markdown(CSS, unsafe_allow_html=True)
