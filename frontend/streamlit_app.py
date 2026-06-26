import pandas as pd
import requests
import streamlit as st

API_BASE = "http://localhost:8000"

st.set_page_config(
    page_title="AWS Agreement Q&A",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Base font */
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #0f1117;
    border-right: 1px solid #1e2130;
}

/* Metric cards */
div[data-testid="metric-container"] {
    background: #1a1d2e;
    border: 1px solid #2a2d3e;
    border-radius: 12px;
    padding: 16px 20px;
}

/* Answer box */
.answer-box {
    background: linear-gradient(135deg, #1a1d2e 0%, #16192a 100%);
    border-left: 4px solid #4f8ef7;
    border-radius: 0 12px 12px 0;
    padding: 20px 24px;
    margin: 16px 0;
    color: #e8eaf6;
    font-size: 15px;
    line-height: 1.7;
}

/* Not-found box */
.notfound-box {
    background: linear-gradient(135deg, #1e1420 0%, #1a1020 100%);
    border-left: 4px solid #f74f6b;
    border-radius: 0 12px 12px 0;
    padding: 20px 24px;
    margin: 16px 0;
    color: #f0b8c0;
    font-size: 15px;
}

/* Source chunk cards */
.chunk-card {
    background: #12141f;
    border: 1px solid #2a2d3e;
    border-radius: 10px;
    padding: 14px 18px;
    margin: 8px 0;
    font-size: 13px;
    color: #a8b4c8;
    line-height: 1.6;
}

.chunk-header {
    color: #4f8ef7;
    font-weight: 600;
    font-size: 13px;
    margin-bottom: 6px;
}

.score-badge {
    display: inline-block;
    background: #1e2d4a;
    color: #4f8ef7;
    border-radius: 20px;
    padding: 2px 10px;
    font-size: 12px;
    font-weight: 600;
    margin-left: 8px;
}

.score-badge-low {
    background: #2d1e1e;
    color: #f77a4f;
}

/* Status bar under answer */
.status-bar {
    display: flex;
    gap: 16px;
    margin-top: 8px;
    font-size: 12px;
    color: #6b7280;
}

.status-found { color: #34d399; }
.status-notfound { color: #f87171; }

/* Tab styling */
button[data-baseweb="tab"] {
    font-size: 15px !important;
    font-weight: 500 !important;
}

/* Dataframe */
div[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }

/* Input */
div[data-testid="stTextInput"] input {
    background: #12141f !important;
    border: 1px solid #2a2d3e !important;
    border-radius: 10px !important;
    color: #e8eaf6 !important;
    font-size: 15px !important;
    padding: 12px 16px !important;
}

/* Buttons */
div.stButton > button {
    border-radius: 8px !important;
    font-weight: 500 !important;
    transition: all 0.2s !important;
}

div.stButton > button:first-child {
    background: #4f8ef7 !important;
    color: white !important;
    border: none !important;
}

div.stButton > button:first-child:hover {
    background: #3a7be0 !important;
    transform: translateY(-1px) !important;
}

/* Spinner */
div[data-testid="stSpinner"] { color: #4f8ef7 !important; }

/* Chat history messages */
.user-msg {
    background: #1a1d2e;
    border-radius: 12px 12px 2px 12px;
    padding: 12px 16px;
    margin: 8px 0;
    color: #e8eaf6;
    text-align: right;
}
.assistant-msg {
    background: #12141f;
    border: 1px solid #2a2d3e;
    border-radius: 2px 12px 12px 12px;
    padding: 12px 16px;
    margin: 8px 0;
    color: #e8eaf6;
}
</style>
""", unsafe_allow_html=True)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚖️ AWS Q&A System")
    st.markdown("---")
    st.markdown("**RAG Pipeline**")
    st.markdown("""
    - 📄 PDF → chunked text  
    - 🔢 Sentence-transformers embeddings  
    - 🗂️ FAISS vector index  
    - 🤖 LLM answer generation  
    """)
    st.markdown("---")
    st.markdown("**Document Index**")

    # Health check
    try:
        health = requests.get(f"{API_BASE}/health", timeout=3).json()
        if health.get("index_ready"):
            st.success("✅ Index loaded")
        else:
            st.warning("⚠️ Not indexed yet")
    except Exception:
        st.error("❌ API offline")

    st.markdown("---")
    if st.button("🔄 Ingest / Re-index", use_container_width=True):
        with st.spinner("Indexing document..."):
            try:
                resp = requests.post(f"{API_BASE}/ingest", timeout=120)
                if resp.ok:
                    d = resp.json()
                    st.success(f"✅ {d['num_chunks']} chunks indexed")
                    st.caption(f"Chunk size: {d['chunk_size']} | Overlap: {d['chunk_overlap']}")
                else:
                    st.error(resp.json().get("detail", "Ingest failed"))
            except Exception as e:
                st.error(f"Error: {e}")

    st.markdown("---")
    st.caption("Built with FastAPI + FAISS + Streamlit")


# ── Main area ─────────────────────────────────────────────────────────────────
tab_chat, tab_analytics = st.tabs(["💬  Chat", "📊  Analytics"])


# ── Chat tab ──────────────────────────────────────────────────────────────────
with tab_chat:
    st.markdown("### Ask a question about the AWS Customer Agreement")
    st.markdown("The system retrieves the most relevant clauses and generates a grounded answer.")

    # Session state for chat history
    if "history" not in st.session_state:
        st.session_state.history = []

    # Suggested questions
    with st.expander("💡 Suggested questions", expanded=False):
        suggestions = [
            "What happens if AWS suspends my account?",
            "How much notice does AWS give before discontinuing a service?",
            "What is the late payment interest rate?",
            "Can I assign this agreement to another company?",
            "What is the damages cap under Section 9?",
            "How does the agreement define 'End User'?",
            "What governing law applies for disputes in India?",
        ]
        cols = st.columns(2)
        for i, s in enumerate(suggestions):
            if cols[i % 2].button(s, key=f"sugg_{i}", use_container_width=True):
                st.session_state["prefill"] = s

    query = st.text_input(
        "Your question:",
        value=st.session_state.pop("prefill", ""),
        placeholder="e.g. What happens if I miss a payment?",
        label_visibility="collapsed",
    )

    col_ask, col_clear = st.columns([1, 5])
    ask_clicked = col_ask.button("Ask ➤", use_container_width=True)
    if col_clear.button("Clear history", use_container_width=False):
        st.session_state.history = []
        st.rerun()

    if ask_clicked and query.strip():
        with st.spinner("Searching document and generating answer..."):
            try:
                resp = requests.post(
                    f"{API_BASE}/ask",
                    json={"query": query.strip()},
                    timeout=120,
                )
                if resp.ok:
                    data = resp.json()
                    st.session_state.history.append(data)
                else:
                    st.error(resp.json().get("detail", "Request failed"))
            except Exception as e:
                st.error(f"Could not reach API: {e}")

    # Display history newest first
    for item in reversed(st.session_state.history):
        st.markdown(f'<div class="user-msg">🙋 {item["query"]}</div>', unsafe_allow_html=True)

        if item["found_in_context"]:
            st.markdown(
                f'<div class="answer-box">🤖 {item["answer"]}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="notfound-box">❌ {item["answer"]}</div>',
                unsafe_allow_html=True,
            )

        found_class = "status-found" if item["found_in_context"] else "status-notfound"
        found_label = "✅ Found in document" if item["found_in_context"] else "❌ Not found in document"
        st.markdown(
            f'<div class="status-bar">'
            f'<span class="{found_class}">{found_label}</span>'
            f'<span>⏱ {item["latency_ms"]:.0f} ms</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

        with st.expander(f"📎 Source chunks ({len(item['sources'])} retrieved)"):
            for s in item["sources"]:
                badge_class = "score-badge" if s["score"] > 0.5 else "score-badge-low"
                st.markdown(
                    f'<div class="chunk-card">'
                    f'<div class="chunk-header">Chunk {s["chunk_id"]}'
                    f'<span class="{badge_class}">score: {s["score"]:.3f}</span>'
                    f'</div>{s["text"]}'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        st.markdown("---")


# ── Analytics tab ─────────────────────────────────────────────────────────────
with tab_analytics:
    st.markdown("### Usage Analytics Dashboard")
    st.markdown("Live metrics from the SQL usage log, updated on each refresh.")

    if st.button("🔄 Refresh analytics", use_container_width=False):
        try:
            resp = requests.get(f"{API_BASE}/analytics", timeout=10)
            if resp.ok:
                data = resp.json()
                st.session_state["analytics"] = data
            else:
                st.error("Could not load analytics")
        except Exception as e:
            st.error(f"API error: {e}")

    if "analytics" in st.session_state:
        data = st.session_state["analytics"]

        # KPI row
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("📥 Total queries", data["total_queries"])
        col2.metric("✅ Answered", data["total_queries"] - data["no_answer_count"])
        col3.metric("❌ Not found", data["no_answer_count"])
        col4.metric("⏱ Avg latency", f"{data['average_latency_ms']:.0f} ms")

        st.markdown("---")

        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown("#### 🔝 Most frequently asked questions")
            if data["most_frequent_questions"]:
                df_freq = pd.DataFrame(data["most_frequent_questions"])
                df_freq.columns = ["Question", "Count"]
                df_freq = df_freq.sort_values("Count", ascending=False)
                st.dataframe(df_freq, use_container_width=True, hide_index=True)

                # Simple bar chart
                st.bar_chart(df_freq.set_index("Question")["Count"])
            else:
                st.info("No data yet — ask some questions first.")

        with col_right:
            st.markdown("#### ❌ Queries with no answer found")
            if data["no_answer_queries"]:
                df_na = pd.DataFrame({"Out-of-scope query": data["no_answer_queries"]})
                st.dataframe(df_na, use_container_width=True, hide_index=True)

                # Answer rate donut-style metric
                if data["total_queries"] > 0:
                    answer_rate = (
                        (data["total_queries"] - data["no_answer_count"])
                        / data["total_queries"]
                        * 100
                    )
                    st.metric(
                        "Answer rate",
                        f"{answer_rate:.1f}%",
                        delta=f"{data['total_queries'] - data['no_answer_count']} answered out of {data['total_queries']}",
                    )
            else:
                st.info("No unanswered queries yet.")
    else:
        st.info("Click **Refresh analytics** to load data.")