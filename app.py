import io
import json
import os
import re
import traceback

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from groq import Groq


# ── GROQ API KEY ─────────────────────────────────────────────
def load_api_key():
    """Load GROQ_API_KEY from Streamlit secrets, env vars, or local config files."""
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass

    key = os.environ.get("GROQ_API_KEY")
    if key:
        return key

    for filename in ["secrets.toml", ".env"]:
        if os.path.exists(filename):
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    for line in f:
                        if "GROQ_API_KEY" in line and "=" in line:
                            val = line.split("=", 1)[1].strip()
                            return val.strip('"').strip("'")
            except Exception:
                pass
    return ""


GROQ_API_KEY = load_api_key()

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="📊",
    layout="wide",
)

if not GROQ_API_KEY:
    st.error(
        "🔑 **Groq API Key not found!** Please set `GROQ_API_KEY` in `.streamlit/secrets.toml`, `secrets.toml`, or `.env`."
    )
    st.stop()

# ── Light Mode CSS ───────────────────────────────────────────
st.markdown(
    """
<style>
.stApp {
    background-color: #f8fafc;
    color: #0f172a;
}
section[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 1px solid #e2e8f0;
}

/* Hero banner */
.hero {
    background: linear-gradient(135deg, #ffffff 0%, #eff6ff 100%);
    border: 1px solid #dbeafe;
    border-radius: 16px;
    padding: 1.5rem 2rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
}
.hero-top {
    display: flex;
    align-items: center;
    gap: 1rem;
}
.hero-icon {
    font-size: 2.4rem;
    line-height: 1;
}
.hero h1 {
    color: #0f172a;
    font-size: 1.75rem;
    font-weight: 700;
    margin: 0;
    letter-spacing: -0.02em;
}
.hero p {
    color: #475569;
    margin: 0.25rem 0 0;
    font-size: 0.96rem;
}

/* 3-step quick guide */
.guide-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.85rem;
    margin-bottom: 1.5rem;
}
.guide-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 0.9rem 1.1rem;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
}
.guide-step {
    display: inline-block;
    background: #eff6ff;
    color: #2563eb;
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    padding: 2px 8px;
    border-radius: 999px;
    margin-bottom: 0.4rem;
}
.guide-title {
    color: #0f172a;
    font-weight: 600;
    font-size: 0.92rem;
    margin-bottom: 0.2rem;
}
.guide-desc {
    color: #64748b;
    font-size: 0.82rem;
    line-height: 1.4;
}

/* Section headers */
.step-header {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    margin: 0.5rem 0 0.75rem;
}
.step-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 26px;
    height: 26px;
    border-radius: 50%;
    background: #2563eb;
    color: #ffffff;
    font-size: 0.8rem;
    font-weight: 700;
    flex-shrink: 0;
}
.step-title {
    color: #0f172a;
    font-size: 1.08rem;
    font-weight: 700;
    margin: 0;
}
.step-sub {
    color: #64748b;
    font-size: 0.84rem;
    margin-left: 0.25rem;
}

/* Metric cards */
.metric-row {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.75rem;
    margin-bottom: 1rem;
}
.mcard {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 0.9rem 1.1rem;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
}
.mcard .ml {
    color: #64748b;
    font-size: 0.74rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.mcard .mv {
    color: #0f172a;
    font-size: 1.55rem;
    font-weight: 700;
    line-height: 1.25;
    margin-top: 0.15rem;
}

/* Schema pills */
.schema-wrap {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 0.85rem 1rem;
    margin-bottom: 1rem;
}
.slabel {
    color: #475569;
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 0.5rem;
}
.spill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #f8fafc;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 4px 10px;
    font-size: 0.8rem;
    font-weight: 500;
    margin: 3px;
}
.spill .dt {
    background: #e0f2fe;
    color: #0369a1;
    border-radius: 4px;
    padding: 1px 6px;
    font-size: 0.7rem;
    font-weight: 600;
}

/* Empty state card */
.empty-box {
    background: #ffffff;
    border: 1px dashed #cbd5e1;
    border-radius: 12px;
    padding: 2rem 1.5rem;
    text-align: center;
    color: #64748b;
    font-size: 0.9rem;
}

/* Chat bubbles */
.chat-user {
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-radius: 14px 14px 4px 14px;
    padding: 0.75rem 1.1rem;
    margin: 0.65rem 0 0.65rem auto;
    color: #1e3a8a;
    font-size: 0.92rem;
    max-width: 75%;
    width: fit-content;
}
.chat-ai {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px 14px 14px 4px;
    padding: 0.85rem 1.1rem;
    margin: 0.65rem 0;
    color: #0f172a;
    font-size: 0.92rem;
    max-width: 88%;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
}
.ai-label {
    color: #2563eb;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    margin-bottom: 0.4rem;
}

/* Code & result boxes */
.code-box {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 0.7rem 0.9rem;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 0.8rem;
    color: #1e293b;
    overflow-x: auto;
    margin-top: 0.5rem;
    white-space: pre-wrap;
}
.result-box {
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-radius: 8px;
    padding: 0.65rem 0.9rem;
    margin-top: 0.5rem;
    color: #166534;
    font-size: 0.88rem;
}
.error-box {
    background: #fef2f2;
    border: 1px solid #fecaca;
    border-radius: 8px;
    padding: 0.65rem 0.9rem;
    margin-top: 0.5rem;
    color: #991b1b;
    font-size: 0.84rem;
}
hr {
    border: none;
    border-top: 1px solid #e2e8f0 !important;
    margin: 1.25rem 0 !important;
}
@media (max-width: 768px) {
    .guide-grid, .metric-row {
        grid-template-columns: 1fr;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


# ── Session state ─────────────────────────────────────────────
for k, v in [("messages", []), ("df", None), ("filename", None)]:
    if k not in st.session_state:
        st.session_state[k] = v


# ── Header & First-Glance Guide ───────────────────────────────
st.markdown(
    """
<div class="hero">
    <div class="hero-top">
        <div class="hero-icon">📊</div>
        <div>
            <h1>AI Data Analyst</h1>
            <p>Upload any CSV spreadsheet and ask questions in plain English — get instant answers, tables, and charts with zero coding.</p>
        </div>
    </div>
</div>
<div class="guide-grid">
    <div class="guide-card">
        <div class="guide-step">Step 1</div>
        <div class="guide-title">Upload your CSV</div>
        <div class="guide-desc">Drop in any spreadsheet or load the included sample sales file with one click.</div>
    </div>
    <div class="guide-card">
        <div class="guide-step">Step 2</div>
        <div class="guide-title">Inspect your data</div>
        <div class="guide-desc">Instantly see row counts, column types, missing values, and a 5-row preview.</div>
    </div>
    <div class="guide-card">
        <div class="guide-step">Step 3</div>
        <div class="guide-title">Ask in plain English</div>
        <div class="guide-desc">Click a suggested question or type your own to get tables, numbers, or charts.</div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)


# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    model_choice = st.selectbox(
        "AI Model",
        ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"],
        help="Choose which Groq AI model writes your data analysis.",
    )
    show_code = st.toggle(
        "Show Python code",
        value=True,
        help="Display the Python/Pandas code generated for each answer.",
    )
    auto_chart = st.toggle(
        "Allow charts",
        value=True,
        help="Allow the AI to create interactive Plotly charts when appropriate.",
    )

    st.divider()
    st.markdown("### 💡 Example Questions")
    st.markdown(
        """
- *"What is the total sales by city?"*
- *"Show the top 5 products by quantity"*
- *"Plot total sales by category as a bar chart"*
- *"Are there any missing values?"*
"""
    )

    st.divider()
    if st.button("🗑️ Clear chat", width="stretch"):
        st.session_state.messages = []
        st.rerun()
    if st.button("🔄 Start over (reset data)", width="stretch"):
        st.session_state.messages = []
        st.session_state.df = None
        st.session_state.filename = None
        st.rerun()


# ── Step 1: Upload Data ───────────────────────────────────────
st.markdown(
    """
<div class="step-header">
    <span class="step-badge">1</span>
    <span class="step-title">Upload Your CSV File</span>
    <span class="step-sub">Choose a file from your computer or try the sample dataset</span>
</div>
""",
    unsafe_allow_html=True,
)

col_up, col_sample = st.columns([3, 1], gap="medium")

with col_up:
    uploaded = st.file_uploader(
        "Upload a CSV file",
        type=["csv"],
        label_visibility="collapsed",
    )
    if uploaded is not None:
        try:
            df = pd.read_csv(uploaded)
            if st.session_state.filename != uploaded.name:
                st.session_state.messages = []
            st.session_state.df = df
            st.session_state.filename = uploaded.name
        except Exception as e:
            st.error(f"Could not read CSV file: {e}")

with col_sample:
    sample_path = "sample_sales.csv"
    if os.path.exists(sample_path):
        st.markdown("<div style='height: 6px'></div>", unsafe_allow_html=True)
        if st.button("📦 Load Sample Sales CSV", width="stretch"):
            try:
                st.session_state.df = pd.read_csv(sample_path)
                st.session_state.filename = sample_path
                st.session_state.messages = []
                st.rerun()
            except Exception as e:
                st.error(f"Could not load sample file: {e}")


# ── Step 2: Dataset Overview ──────────────────────────────────
st.divider()
st.markdown(
    """
<div class="step-header">
    <span class="step-badge">2</span>
    <span class="step-title">Dataset Overview</span>
    <span class="step-sub">Quick summary of your columns and sample rows</span>
</div>
""",
    unsafe_allow_html=True,
)

if st.session_state.df is not None:
    df = st.session_state.df
    nulls = int(df.isnull().sum().sum())
    null_color = "#dc2626" if nulls > 0 else "#16a34a"

    st.caption(f"Loaded file: **{st.session_state.filename}**")
    st.markdown(
        f"""
    <div class="metric-row">
        <div class="mcard">
            <div class="ml">Total Rows</div>
            <div class="mv">{df.shape[0]:,}</div>
        </div>
        <div class="mcard">
            <div class="ml">Total Columns</div>
            <div class="mv">{df.shape[1]}</div>
        </div>
        <div class="mcard">
            <div class="ml">Missing Values</div>
            <div class="mv" style="color:{null_color}">{nulls:,}</div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    type_labels = {
        "int64": "Whole Number",
        "float64": "Decimal",
        "object": "Text",
        "str": "Text",
        "bool": "Yes/No",
        "datetime64[ns]": "Date",
    }
    schema_html = '<div class="schema-wrap"><div class="slabel">Columns &amp; Data Types</div>'
    for col in df.columns:
        dt = str(df[col].dtype)
        dt_label = type_labels.get(dt, dt)
        schema_html += f'<span class="spill">{col}<span class="dt">{dt_label}</span></span>'
    schema_html += "</div>"
    st.markdown(schema_html, unsafe_allow_html=True)

    st.markdown('<div class="slabel">Data Preview (First 5 Rows)</div>', unsafe_allow_html=True)
    st.dataframe(df.head(5), width="stretch", height=215)
else:
    st.markdown(
        """
    <div class="empty-box">
        📄 No dataset loaded yet. Upload a CSV file in <b>Step 1</b> (or click <b>Load Sample Sales CSV</b>) to view your data summary here.
    </div>
    """,
        unsafe_allow_html=True,
    )


# ── Step 3: Ask Questions & Conversation ──────────────────────
st.divider()
st.markdown(
    """
<div class="step-header">
    <span class="step-badge">3</span>
    <span class="step-title">Ask Questions</span>
    <span class="step-sub">Pick a quick suggestion or type your own question below</span>
</div>
""",
    unsafe_allow_html=True,
)


def clean_generated_code(raw_code: str) -> str:
    """Strip reasoning tags and markdown fences from LLM output."""
    cleaned = re.sub(r"<think>.*?</think>", "", raw_code, flags=re.DOTALL).strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if len(lines) >= 2 and lines[-1].strip().startswith("```"):
            cleaned = "\n".join(lines[1:-1]).strip()
        else:
            cleaned = "\n".join(lines[1:]).strip()
    return cleaned


def run_query(user_query: str):
    """Generate and execute Pandas/Plotly code for the user's question."""
    user_query = user_query.strip()
    if not user_query or st.session_state.df is None:
        return

    df = st.session_state.df
    schema_lines = [
        f"  - {col} ({df[col].dtype}): sample={df[col].dropna().head(3).tolist()}"
        for col in df.columns
    ]
    chart_rule = (
        "4. ALWAYS use plotly (px or go) for ALL charts — NEVER use df.plot() or matplotlib."
        if auto_chart
        else "4. Do NOT generate charts; return a DataFrame, Series, or scalar value in `result`."
    )

    system_prompt = f"""You are an expert Python/pandas data analyst.
DataFrame `df` schema:
{chr(10).join(schema_lines)}
Shape: {df.shape[0]} rows x {df.shape[1]} cols

Rules:
1. Write ONLY executable Python — no markdown, no comments, no explanation.
2. Assign final answer to variable `result`.
3. `result` = DataFrame/Series (table) | number/string (scalar) | plotly Figure (chart).
{chart_rule}
"""

    try:
        resp = Groq(api_key=GROQ_API_KEY).chat.completions.create(
            model=model_choice,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_query},
            ],
            temperature=0.1,
            max_tokens=2048,
        )
        code = clean_generated_code(resp.choices[0].message.content or "")
    except Exception as e:
        st.error(f"Groq API error: {e}")
        return

    lv = {"df": df.copy(), "pd": pd, "px": px, "go": go, "io": io, "json": json}
    try:
        exec(code, lv)
        result = lv.get("result", None)
    except Exception:
        err = traceback.format_exc()
        st.session_state.messages += [
            {"role": "user", "content": user_query, "filename": st.session_state.filename},
            {
                "role": "assistant",
                "content": f'<div class="error-box">⚠️ Could not run the generated analysis:<br><pre>{err}</pre></div>'
                + (f'<div class="code-box">{code.replace("<", "&lt;").replace(">", "&gt;")}</div>' if show_code else ""),
            },
        ]
        st.rerun()
        return

    html = ""
    if show_code:
        html += f'<div class="code-box">{code.replace("<", "&lt;").replace(">", "&gt;")}</div>'

    chart_obj = table_obj = None
    if result is None:
        html += '<div class="result-box">✅ Analysis complete.</div>'
    elif isinstance(result, go.Figure):
        chart_obj = result
        html += '<div class="result-box">📊 Chart generated below.</div>'
    elif isinstance(result, pd.DataFrame):
        table_obj = result.head(50)
        html += f'<div class="result-box">📋 Showing {min(len(result), 50)} of {len(result)} rows.</div>'
    elif isinstance(result, pd.Series):
        table_obj = result.reset_index().head(50)
        html += f'<div class="result-box">📋 Showing {min(len(result), 50)} of {len(result)} items.</div>'
    else:
        html += f'<div class="result-box">✅ Answer: <b>{result}</b></div>'

    st.session_state.messages += [
        {"role": "user", "content": user_query, "filename": st.session_state.filename},
        {"role": "assistant", "content": html, "chart": chart_obj, "table": table_obj},
    ]
    st.rerun()


if st.session_state.df is not None:
    df = st.session_state.df
    num_cols = df.select_dtypes("number").columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "str", "category"]).columns.tolist()

    suggestions = []
    if cat_cols and num_cols:
        suggestions.append(f"Total {num_cols[0]} by {cat_cols[0]}")
    if num_cols:
        suggestions.append(f"Top 5 rows by {num_cols[0]}")
        suggestions.append(f"Average {num_cols[0]}")
    suggestions.append("Summary statistics for all columns")

    st.markdown('<div class="slabel">Suggested Questions (Click to Run)</div>', unsafe_allow_html=True)
    sug_cols = st.columns(min(len(suggestions), 4))
    for i, (c, s) in enumerate(zip(sug_cols, suggestions[:4])):
        with c:
            if st.button(f"⚡ {s}", key=f"sq_{i}", width="stretch"):
                st.session_state._pending_query = s

    st.markdown('<div class="slabel" style="margin-top:1rem">Conversation</div>', unsafe_allow_html=True)
    if not st.session_state.messages:
        st.markdown(
            """
        <div class="empty-box">
            💬 No questions asked yet. Click a suggestion above or type your question in the box at the bottom.
        </div>
        """,
            unsafe_allow_html=True,
        )

    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-user">💬 {msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(
                f'<div class="chat-ai"><div class="ai-label">🤖 AI Data Analyst</div>{msg["content"]}</div>',
                unsafe_allow_html=True,
            )
            if msg.get("chart") is not None:
                st.plotly_chart(msg["chart"], width="stretch")
            if msg.get("table") is not None:
                st.dataframe(msg["table"], width="stretch")

    if hasattr(st.session_state, "_pending_query"):
        q = st.session_state._pending_query
        del st.session_state._pending_query
        run_query(q)

    prompt = st.chat_input("Ask a question about your data (e.g., 'What is the total sales by city?')")
    if prompt:
        run_query(prompt)
else:
    st.markdown(
        """
    <div class="empty-box">
        ⬆️ Upload a CSV file in <b>Step 1</b> to unlock suggested questions and the AI chat.
    </div>
    """,
        unsafe_allow_html=True,
    )
