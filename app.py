import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from groq import Groq
import io
import traceback
import json

# ── GROQ API KEY ─────────────────────────────────────────────
import os

def load_api_key():
    # 1. Try Streamlit secrets (looks in .streamlit/secrets.toml or cloud settings)
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass

    # 2. Try environment variables
    key = os.environ.get("GROQ_API_KEY")
    if key:
        return key

    # 3. Try reading from root configuration files (secrets.toml / .env)
    for filename in ["secrets.toml", ".env"]:
        if os.path.exists(filename):
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    for line in f:
                        if "GROQ_API_KEY" in line and "=" in line:
                            val = line.split("=", 1)[1].strip()
                            # Strip quotes
                            return val.strip('"').strip("'")
            except Exception:
                pass
    return ""

GROQ_API_KEY = load_api_key()

if not GROQ_API_KEY:
    st.error("🔑 **Groq API Key not found!** Please set your `GROQ_API_KEY` in `secrets.toml` or `.env` in the root folder.")
    st.stop()

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="AI Data Analyst",
    page_icon="🤖",
    layout="wide"
)

# ── CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global ── */
* { box-sizing: border-box; }
.stApp { background-color: #0b0f1a; }
section[data-testid="stSidebar"] { background: #0f1320 !important; border-right: 1px solid #1e2744; }
section[data-testid="stSidebar"] * { color: #94a3b8; }

/* ── Header ── */
.hero {
    background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 60%, #0f3460 100%);
    padding: 2rem 2.5rem; border-radius: 20px; margin-bottom: 2rem;
    border: 1px solid #2d3a6b;
    display: flex; align-items: center; gap: 1.2rem;
}
.hero-icon { font-size: 2.8rem; }
.hero h1 { color: #f1f5f9; font-size: 1.9rem; font-weight: 700; margin: 0; letter-spacing: -0.5px; }
.hero p  { color: #94a3b8; margin: 4px 0 0; font-size: 0.92rem; }

/* ── Metric cards ── */
.metric-row { display: flex; gap: 12px; margin-top: 1rem; }
.mcard {
    flex: 1; background: #131929; border: 1px solid #1e2744;
    border-radius: 14px; padding: 1rem 1.2rem;
}
.mcard .ml { color: #475569; font-size: 0.7rem; font-weight: 600; text-transform: uppercase; letter-spacing: .07em; }
.mcard .mv { color: #f1f5f9; font-size: 1.7rem; font-weight: 700; line-height: 1.2; }
.mcard .ms { color: #64748b; font-size: 0.75rem; }

/* ── Section label ── */
.slabel {
    color: #475569; font-size: 0.7rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: .1em; margin-bottom: 8px;
}

/* ── Schema pills ── */
.spill {
    display: inline-block; background: #131929; color: #7dd3fc;
    border: 1px solid #1e3a5f; border-radius: 8px;
    padding: 3px 10px; font-size: 0.76rem; font-family: monospace; margin: 2px;
}
.spill .dt {
    background: #0d2218; color: #4ade80;
    border-radius: 4px; padding: 1px 5px;
    font-size: 0.68rem; margin-left: 5px;
}

/* ── Upload area ── */
.upload-hint {
    background: #131929; border: 2px dashed #1e2744;
    border-radius: 16px; padding: 3rem; text-align: center;
}
.upload-hint .icon { font-size: 2.5rem; margin-bottom: .5rem; }
.upload-hint p { color: #475569; font-size: 0.88rem; margin: 0; }

/* ── Suggestion chips ── */
.stButton > button {
    background: #131929 !important; color: #94a3b8 !important;
    border: 1px solid #1e2744 !important; border-radius: 10px !important;
    font-size: 0.82rem !important; padding: 0.45rem 0.9rem !important;
    transition: all .15s !important;
}
.stButton > button:hover {
    background: #1e2744 !important; color: #e2e8f0 !important;
    border-color: #6366f1 !important;
}

/* ── Chat bubbles ── */
.chat-user {
    background: linear-gradient(135deg, #1e3a5f, #1e2f5a);
    border: 1px solid #2d5a8e; border-radius: 18px 18px 4px 18px;
    padding: .75rem 1.1rem; margin: .6rem 0 .6rem auto;
    color: #bfdbfe; font-size: 0.9rem; max-width: 70%;
    width: fit-content;
}
.chat-ai {
    background: #131929; border: 1px solid #1e2744;
    border-radius: 18px 18px 18px 4px;
    padding: .75rem 1.1rem; margin: .6rem 0;
    color: #e2e8f0; font-size: 0.9rem; max-width: 82%;
}
.ai-label {
    color: #6366f1; font-size: 0.72rem; font-weight: 700;
    letter-spacing: .05em; margin-bottom: 6px; display: flex; align-items: center; gap: 5px;
}

/* ── Code & result boxes ── */
.code-box {
    background: #080c14; border: 1px solid #1e2744; border-radius: 10px;
    padding: .75rem 1rem; font-family: 'Courier New', monospace;
    font-size: 0.79rem; color: #7dd3fc; overflow-x: auto; margin-top: 8px;
    white-space: pre-wrap;
}
.result-box {
    background: #0a1628; border: 1px solid #1e4d6b; border-radius: 10px;
    padding: .7rem 1rem; margin-top: 8px; color: #38bdf8; font-size: 0.85rem;
    display: flex; align-items: center; gap: 6px;
}
.error-box {
    background: #160808; border: 1px solid #7f1d1d; border-radius: 10px;
    padding: .7rem 1rem; margin-top: 8px; color: #fca5a5; font-size: 0.82rem;
}

/* ── Divider ── */
hr { border: none; border-top: 1px solid #1e2744 !important; margin: 1.5rem 0 !important; }

/* ── Bottom bar ── */
.bottom-wrap {
    position: fixed; bottom: 0; left: 0; right: 0; z-index: 9999;
    background: #0b0f1a;
    border-top: 1px solid #1e2744;
    padding: 0.7rem 1.5rem 0.85rem;
}
.bottom-inner {
    max-width: 100%; display: flex; align-items: center; gap: 10px;
}
/* style the text input inside bottom bar */
.bottom-field input {
    background: #131929 !important;
    border: 1.5px solid #2d3a6b !important;
    border-radius: 12px !important;
    color: #e2e8f0 !important;
    font-size: 0.9rem !important;
    padding: 0.6rem 1.1rem !important;
    width: 100% !important;
    transition: border-color .2s !important;
}
.bottom-field input:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.15) !important;
    outline: none !important;
}
.bottom-field input::placeholder { color: #334155 !important; }
.bottom-field label,
.bottom-field div[data-baseweb="form-control-label"] { display: none !important; }
.bottom-field div[data-baseweb="input"] { background: transparent !important; border: none !important; box-shadow: none !important; }

/* Send button */
.send-btn > button {
    background: linear-gradient(135deg, #6366f1, #4f46e5) !important;
    color: #fff !important; border: none !important;
    border-radius: 12px !important; font-size: 0.9rem !important;
    font-weight: 600 !important; padding: 0.6rem 1.6rem !important;
    white-space: nowrap !important; height: 42px !important;
    cursor: pointer !important; transition: opacity .15s !important;
}
.send-btn > button:hover { opacity: 0.88 !important; }

/* spacer so content doesn't hide behind bar */
.page-bottom-pad { height: 80px; }
</style>
""", unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────
for k, v in [("messages", []), ("df", None), ("filename", None), ("_input_key", 0)]:
    if k not in st.session_state:
        st.session_state[k] = v


# ── Hero header ───────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-icon">🤖</div>
    <div>
        <h1>AI Data Analyst</h1>
        <p>Upload any CSV · Ask in plain English · Get instant answers, charts & insights</p>
    </div>
</div>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="slabel" style="margin-top:.5rem">Model</div>', unsafe_allow_html=True)
    model_choice = st.selectbox(
        "model", ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "gemma2-9b-it"],
        label_visibility="collapsed"
    )
    st.markdown('<div class="slabel" style="margin-top:1rem">Options</div>', unsafe_allow_html=True)
    show_code  = st.toggle("Show generated code", value=True)
    auto_chart = st.toggle("Auto-generate charts",  value=True)

    st.divider()
    st.markdown('<div class="slabel">Sample datasets</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size:0.82rem;line-height:2.1;color:#475569">
        📦 <b style="color:#7dd3fc">sales.csv</b> — orders & revenue<br>
        👤 <b style="color:#7dd3fc">students.csv</b> — marks & placement<br>
        🏏 <b style="color:#7dd3fc">ipl.csv</b> — cricket statistics<br>
        🌍 <b style="color:#7dd3fc">countries.csv</b> — GDP & population
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    if st.button("🗑️ Clear chat", width="stretch"):
        st.session_state.messages = []
        st.rerun()
    if st.button("🔄 Reset all", width="stretch"):
        st.session_state.messages = []
        st.session_state.df       = None
        st.session_state.filename = None
        st.rerun()


# ── Upload + Schema ───────────────────────────────────────────
col_up, col_sc = st.columns([1, 1], gap="large")

with col_up:
    st.markdown('<div class="slabel">Upload your data</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("csv", type=["csv"], label_visibility="collapsed")
    if uploaded:
        try:
            df = pd.read_csv(uploaded)
            st.session_state.df       = df
            st.session_state.filename = uploaded.name
            if st.session_state.messages:
                if st.session_state.messages[0].get("filename","") != uploaded.name:
                    st.session_state.messages = []
        except Exception as e:
            st.error(f"Could not read file: {e}")

    if st.session_state.df is not None:
        df = st.session_state.df
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f'<div class="mcard"><div class="ml">Rows</div><div class="mv">{df.shape[0]:,}</div></div>', unsafe_allow_html=True)
        with c2:
            st.markdown(f'<div class="mcard"><div class="ml">Columns</div><div class="mv">{df.shape[1]}</div></div>', unsafe_allow_html=True)
        with c3:
            nulls = int(df.isnull().sum().sum())
            color = "#ef4444" if nulls > 0 else "#4ade80"
            st.markdown(f'<div class="mcard"><div class="ml">Missing</div><div class="mv" style="color:{color}">{nulls}</div><div class="ms">values</div></div>', unsafe_allow_html=True)

with col_sc:
    if st.session_state.df is not None:
        df = st.session_state.df
        st.markdown('<div class="slabel">Schema</div>', unsafe_allow_html=True)
        schema_html = ""
        for col in df.columns:
            dt = str(df[col].dtype)
            dt_s = {"int64":"int","float64":"float","object":"str","bool":"bool","datetime64[ns]":"date"}.get(dt, dt)
            schema_html += f'<span class="spill">{col}<span class="dt">{dt_s}</span></span>'
        st.markdown(schema_html, unsafe_allow_html=True)
        st.markdown('<div class="slabel" style="margin-top:1rem">Preview — first 5 rows</div>', unsafe_allow_html=True)
        st.dataframe(df.head(5), width="stretch", height=175)
    else:
        st.markdown("""
        <div class="upload-hint">
            <div class="icon">📊</div>
            <p>Upload a CSV on the left to see its schema and a live preview here</p>
        </div>""", unsafe_allow_html=True)


# ── Quick question chips ──────────────────────────────────────
if st.session_state.df is not None:
    df = st.session_state.df
    st.divider()
    st.markdown('<div class="slabel">Quick questions</div>', unsafe_allow_html=True)
    num_cols = df.select_dtypes("number").columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "str"]).columns.tolist()
    sugs = []
    if num_cols:
        sugs.append(f"Top 10 rows by {num_cols[0]}")
        sugs.append(f"Average {num_cols[0]}")
        if len(num_cols) > 1:
            sugs.append(f"Correlation between {num_cols[0]} and {num_cols[1]}")
    if cat_cols and num_cols:
        sugs.append(f"Group by {cat_cols[0]}, sum {num_cols[0]}")
    sugs += ["Missing values summary", "Full dataset statistics"]

    cols = st.columns(min(len(sugs), 4))
    for i, (c, s) in enumerate(zip(cols, sugs[:4])):
        with c:
            if st.button(f"⚡ {s}", key=f"sq{i}", width="stretch"):
                st.session_state._pending_query = s


# ── Chat history ──────────────────────────────────────────────
st.divider()
st.markdown('<div class="slabel">Conversation</div>', unsafe_allow_html=True)

if not st.session_state.messages:
    st.markdown("""
    <div style="text-align:center;padding:2rem 0;color:#334155;font-size:0.88rem">
        No messages yet — ask a question below to get started
    </div>""", unsafe_allow_html=True)

for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f'<div class="chat-user">💬 {msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="chat-ai"><div class="ai-label">🤖 AI Analyst</div>{msg["content"]}</div>', unsafe_allow_html=True)
        if msg.get("chart"):
            st.plotly_chart(msg["chart"], width="stretch")
        if msg.get("table") is not None:
            st.dataframe(msg["table"], width="stretch")

st.markdown('<div class="page-bottom-pad"></div>', unsafe_allow_html=True)


# ── Query function ────────────────────────────────────────────
def run_query(user_query):
    user_query = user_query.strip()
    if not user_query or st.session_state.df is None:
        return
    df = st.session_state.df
    schema_lines = [
        f"  - {col} ({df[col].dtype}): sample={df[col].dropna().head(3).tolist()}"
        for col in df.columns
    ]
    system_prompt = f"""You are an expert Python/pandas data analyst.
DataFrame `df` schema:
{chr(10).join(schema_lines)}
Shape: {df.shape[0]} rows x {df.shape[1]} cols

Rules:
1. Write ONLY executable Python — no markdown, no comments, no explanation.
2. Assign final answer to variable `result`.
3. `result` = DataFrame/Series (table) | number/string (scalar) | plotly Figure (chart).
4. ALWAYS use plotly (px or go) for ALL charts — NEVER use df.plot() or matplotlib.
"""
    try:
        resp = Groq(api_key=GROQ_API_KEY).chat.completions.create(
            model=model_choice,
            messages=[{"role":"system","content":system_prompt},{"role":"user","content":user_query}],
            temperature=0.1, max_tokens=1024
        )
        code = resp.choices[0].message.content.strip()
        if code.startswith("```"):
            code = "\n".join(code.split("\n")[1:-1])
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
            {"role":"user",      "content": user_query, "filename": st.session_state.filename},
            {"role":"assistant", "content": f'<div class="error-box">⚠️ Code error<br><pre>{err}</pre></div>'
                                           + (f'<div class="code-box">{code}</div>' if show_code else "")}
        ]
        st.rerun()
        return

    html = ""
    if show_code:
        html += f'<div class="code-box">{code.replace("<","&lt;").replace(">","&gt;")}</div>'

    chart_obj = table_obj = None
    if result is None:
        html += '<div class="result-box">✅ Done</div>'
    elif isinstance(result, go.Figure):
        chart_obj = result
        html += '<div class="result-box">📊 Chart ready</div>'
    elif isinstance(result, pd.DataFrame):
        table_obj = result.head(50)
        html += f'<div class="result-box">📋 {min(len(result),50)} of {len(result)} rows</div>'
    elif isinstance(result, pd.Series):
        table_obj = result.reset_index().head(50)
        html += f'<div class="result-box">📋 {len(result)} items</div>'
    else:
        html += f'<div class="result-box">✅ &nbsp;<b>{result}</b></div>'

    st.session_state.messages += [
        {"role":"user",      "content": user_query, "filename": st.session_state.filename},
        {"role":"assistant", "content": html, "chart": chart_obj, "table": table_obj}
    ]
    st.rerun()


# ── Pending suggestion ────────────────────────────────────────
if hasattr(st.session_state, "_pending_query"):
    q = st.session_state._pending_query
    del st.session_state._pending_query
    run_query(q)


# ── Fixed bottom input bar ────────────────────────────────────
st.markdown('<div class="bottom-wrap"><div class="bottom-inner">', unsafe_allow_html=True)

if st.session_state.df is not None:
    with st.form(key=f"qform_{st.session_state._input_key}", clear_on_submit=True):
        col_inp, col_btn = st.columns([10, 1])
        with col_inp:
            st.markdown('<div class="bottom-field">', unsafe_allow_html=True)
            query = st.text_input(
                "q", value="",
                placeholder="Ask a question — e.g. 'top 5 by marks'  •  'plot placement by branch'",
                label_visibility="collapsed",
            )
            st.markdown('</div>', unsafe_allow_html=True)
        with col_btn:
            st.markdown('<div class="send-btn">', unsafe_allow_html=True)
            send = st.form_submit_button("Send ➤", width="stretch")
            st.markdown('</div>', unsafe_allow_html=True)

    if send and query.strip():
        st.session_state._input_key += 1
        run_query(query)
else:
    st.markdown("""
    <div style="width:100%;text-align:center;color:#334155;font-size:0.88rem;padding:.4rem 0">
        ⬆️ &nbsp; Upload a CSV file above to start asking questions
    </div>""", unsafe_allow_html=True)

st.markdown('</div></div>', unsafe_allow_html=True)