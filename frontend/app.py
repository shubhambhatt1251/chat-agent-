import streamlit as st
import requests
import pandas as pd

st.set_page_config(
    page_title="Titanic Chat Agent",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE_URL = "http://localhost:8000"

st.markdown("""
<style>
    /* ========== IMPORTS ========== */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap');

    /* ========== RESET & BASE ========== */
    *, *::before, *::after {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        -webkit-font-smoothing: antialiased;
    }

    /* ========== MAIN BACKGROUND ========== */
    .stApp {
        background: #09090b;
    }
    
    [data-testid="stSidebar"] {
        background: #0c0c0f;
        border-right: 1px solid rgba(255,255,255,0.06);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #a1a1aa;
    }

    /* ========== HIDE STREAMLIT DEFAULTS ========== */
    #MainMenu, footer, header { visibility: hidden; }
    .stDeployButton { display: none; }
    [data-testid="stToolbar"] { display: none; }
    [data-testid="stDecoration"] { display: none; }
    .block-container { padding-top: 1rem !important; padding-bottom: 0 !important; }

    /* ========== HEADER ========== */
    .hero-header {
        text-align: center;
        padding: 2.5rem 1rem 1.5rem 1rem;
        position: relative;
    }
    .hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(99, 102, 241, 0.1);
        border: 1px solid rgba(99, 102, 241, 0.2);
        color: #818cf8;
        padding: 6px 14px;
        border-radius: 100px;
        font-size: 0.75rem;
        font-weight: 500;
        letter-spacing: 0.02em;
        margin-bottom: 1rem;
    }
    .hero-title {
        font-size: 2.75rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        line-height: 1.1;
        margin-bottom: 0.75rem;
        background: linear-gradient(135deg, #f9fafb 0%, #d4d4d8 40%, #818cf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .hero-subtitle {
        color: #71717a;
        font-size: 1rem;
        font-weight: 400;
        line-height: 1.6;
        max-width: 480px;
        margin: 0 auto;
    }

    /* ========== SUGGESTION CHIPS ========== */
    .chips-container {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        justify-content: center;
        padding: 0.5rem 0 1.5rem 0;
    }
    
    /* Style the Streamlit buttons as chips */
    .stButton > button {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        color: #a1a1aa !important;
        border-radius: 12px !important;
        padding: 0.6rem 1.2rem !important;
        font-size: 0.85rem !important;
        font-weight: 400 !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
        cursor: pointer !important;
        width: 100% !important;
    }
    .stButton > button:hover {
        background: rgba(99, 102, 241, 0.08) !important;
        border-color: rgba(99, 102, 241, 0.25) !important;
        color: #c7d2fe !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.1) !important;
    }
    .stButton > button:active {
        transform: translateY(0) !important;
    }

    /* ========== CHAT MESSAGES ========== */
    .chat-user {
        display: flex;
        justify-content: flex-end;
        margin: 1rem 0;
        animation: slideInRight 0.3s ease-out;
    }
    .chat-user-bubble {
        background: linear-gradient(135deg, #4f46e5 0%, #6366f1 50%, #818cf8 100%);
        color: #ffffff;
        padding: 0.875rem 1.25rem;
        border-radius: 20px 20px 6px 20px;
        max-width: 75%;
        font-size: 0.9rem;
        line-height: 1.65;
        font-weight: 400;
        box-shadow: 0 4px 20px rgba(79, 70, 229, 0.25), 0 0 0 1px rgba(255,255,255,0.05) inset;
    }

    .chat-bot {
        display: flex;
        justify-content: flex-start;
        margin: 1rem 0;
        gap: 12px;
        animation: slideInLeft 0.3s ease-out;
    }
    .chat-bot-avatar {
        width: 36px;
        height: 36px;
        border-radius: 12px;
        background: linear-gradient(135deg, #1e1b4b 0%, #312e81 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1rem;
        flex-shrink: 0;
        border: 1px solid rgba(99, 102, 241, 0.2);
    }
    .chat-bot-bubble {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.06);
        color: #d4d4d8;
        padding: 1rem 1.25rem;
        border-radius: 6px 20px 20px 20px;
        max-width: 80%;
        font-size: 0.9rem;
        line-height: 1.75;
        font-weight: 400;
        backdrop-filter: blur(10px);
    }
    .chat-bot-bubble code {
        font-family: 'JetBrains Mono', monospace !important;
        background: rgba(0,0,0,0.3);
        padding: 2px 6px;
        border-radius: 4px;
        font-size: 0.82rem;
        color: #a5b4fc;
    }
    .chat-bot-bubble strong {
        color: #e4e4e7;
        font-weight: 600;
    }

    /* ========== ANIMATIONS ========== */
    @keyframes slideInRight {
        from { opacity: 0; transform: translateX(16px); }
        to { opacity: 1; transform: translateX(0); }
    }
    @keyframes slideInLeft {
        from { opacity: 0; transform: translateX(-16px); }
        to { opacity: 1; transform: translateX(0); }
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes pulse {
        0%, 100% { opacity: 0.4; }
        50% { opacity: 1; }
    }

    /* ========== SIDEBAR ========== */
    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 0.5rem 0 1.25rem 0;
    }
    .sidebar-brand-icon {
        width: 40px;
        height: 40px;
        border-radius: 12px;
        background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.2rem;
    }
    .sidebar-brand-text {
        font-size: 1.1rem;
        font-weight: 700;
        color: #f4f4f5;
        letter-spacing: -0.01em;
    }
    .sidebar-brand-sub {
        font-size: 0.7rem;
        color: #52525b;
        font-weight: 400;
    }

    .stat-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10px;
        margin: 1rem 0;
    }
    .stat-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 14px;
        padding: 1rem;
        text-align: center;
        transition: all 0.2s ease;
    }
    .stat-card:hover {
        border-color: rgba(99, 102, 241, 0.2);
        background: rgba(99, 102, 241, 0.04);
    }
    .stat-number {
        font-size: 1.75rem;
        font-weight: 800;
        background: linear-gradient(135deg, #818cf8, #6366f1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.02em;
    }
    .stat-label {
        font-size: 0.7rem;
        color: #52525b;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
        margin-top: 2px;
    }

    .section-title {
        font-size: 0.7rem;
        color: #52525b;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 600;
        margin: 1.5rem 0 0.75rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid rgba(255,255,255,0.04);
    }

    .column-tag {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.06);
        padding: 5px 10px;
        border-radius: 8px;
        margin: 3px;
        font-size: 0.78rem;
        color: #a1a1aa;
        transition: all 0.15s ease;
    }
    .column-tag:hover {
        border-color: rgba(99, 102, 241, 0.2);
        color: #c7d2fe;
    }
    .column-type {
        font-size: 0.65rem;
        color: #52525b;
        font-family: 'JetBrains Mono', monospace !important;
    }

    .sidebar-footer {
        margin-top: 2rem;
        padding-top: 1rem;
        border-top: 1px solid rgba(255,255,255,0.04);
        text-align: center;
    }
    .sidebar-footer p {
        font-size: 0.7rem !important;
        color: #3f3f46 !important;
    }

    /* ========== CHAT INPUT ========== */
    [data-testid="stChatInput"] {
        background: transparent !important;
    }
    [data-testid="stChatInput"] > div {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 16px !important;
    }
    [data-testid="stChatInput"] textarea {
        color: #e4e4e7 !important;
        font-size: 0.9rem !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #52525b !important;
    }

    /* ========== DATA TABLE ========== */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.06);
    }
    .stDataFrame [data-testid="stTable"] {
        font-size: 0.8rem;
    }

    /* ========== SPINNER ========== */
    .thinking-indicator {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 1rem 0;
        animation: fadeIn 0.3s ease;
    }
    .thinking-dots {
        display: flex;
        gap: 4px;
    }
    .thinking-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #6366f1;
        animation: pulse 1.4s infinite ease-in-out;
    }
    .thinking-dot:nth-child(2) { animation-delay: 0.2s; }
    .thinking-dot:nth-child(3) { animation-delay: 0.4s; }
    .thinking-text {
        color: #71717a;
        font-size: 0.85rem;
        font-weight: 400;
    }

    /* ========== CHART IMAGE ========== */
    .chart-container {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.06);
        margin: 0.75rem 0;
        animation: fadeIn 0.4s ease;
    }

    /* ========== DIVIDER ========== */
    .divider {
        height: 1px;
        background: rgba(255,255,255,0.04);
        margin: 1rem 0;
    }

    /* ========== EMPTY STATE ========== */
    .empty-state {
        text-align: center;
        padding: 2rem 0;
        animation: fadeIn 0.5s ease;
    }
    .empty-icon {
        font-size: 3rem;
        margin-bottom: 0.5rem;
        opacity: 0.3;
    }
    .empty-text {
        color: #3f3f46;
        font-size: 0.85rem;
    }

    /* ========== NUCLEAR DARK MODE — KILL ALL WHITE ========== */
    
    /* Every container and wrapper */
    .main .block-container,
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"],
    [data-testid="stBottomBlockContainer"],
    [data-testid="stMainBlockContainer"],
    [data-testid="stVerticalBlock"],
    section[data-testid="stSidebar"] > div,
    .stApp > header,
    .stApp > div {
        background-color: #09090b !important;
        color: #d4d4d8 !important;
    }

    /* Sidebar inner */
    section[data-testid="stSidebar"] > div:first-child {
        background-color: #0c0c0f !important;
    }
    [data-testid="stSidebarContent"] {
        background-color: #0c0c0f !important;
    }

    /* Dataframe / Table — the big white offender */
    [data-testid="stDataFrame"],
    [data-testid="stDataFrame"] > div,
    [data-testid="stDataFrame"] iframe,
    .stDataFrame,
    .stDataFrame > div,
    .stDataFrame iframe {
        background-color: #0c0c0f !important;
        border-color: rgba(255,255,255,0.06) !important;
    }
    [data-testid="stDataFrame"] iframe {
        filter: invert(0.93) hue-rotate(180deg) !important;
        border-radius: 10px !important;
    }

    /* All text elements */
    p, span, li, td, th, label, div {
        color: inherit;
    }
    h1, h2, h3, h4, h5, h6 {
        color: #f4f4f5 !important;
    }

    /* Error / Warning / Info / Success boxes */
    [data-testid="stAlert"],
    .stAlert,
    [data-baseweb="notification"] {
        background-color: rgba(239, 68, 68, 0.08) !important;
        color: #fca5a5 !important;
        border-color: rgba(239, 68, 68, 0.2) !important;
        border-radius: 12px !important;
    }

    /* Spinner */
    .stSpinner > div {
        border-top-color: #6366f1 !important;
    }
    [data-testid="stStatusWidget"],
    [data-testid="stStatusWidget"] > div {
        background-color: #09090b !important;
        color: #a1a1aa !important;
        border-color: rgba(255,255,255,0.06) !important;
    }

    /* Selectbox / Multiselect */
    [data-baseweb="select"] > div,
    [data-baseweb="input"] > div {
        background-color: #18181b !important;
        border-color: rgba(255,255,255,0.08) !important;
        color: #d4d4d8 !important;
    }
    [data-baseweb="popover"] > div,
    [data-baseweb="menu"] {
        background-color: #18181b !important;
        border-color: rgba(255,255,255,0.08) !important;
    }
    [data-baseweb="menu"] li {
        color: #d4d4d8 !important;
    }
    [data-baseweb="menu"] li:hover {
        background-color: rgba(99, 102, 241, 0.1) !important;
    }

    /* Expander */
    [data-testid="stExpander"],
    [data-testid="stExpander"] > div {
        background-color: transparent !important;
        border-color: rgba(255,255,255,0.06) !important;
    }
    [data-testid="stExpander"] summary {
        color: #a1a1aa !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #09090b; }
    ::-webkit-scrollbar-thumb { background: #27272a; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #3f3f46; }

    /* Bottom bar / chat input container */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"] {
        background-color: #09090b !important;
    }

    /* Image containers */
    [data-testid="stImage"],
    [data-testid="stImage"] > div {
        background-color: transparent !important;
    }
    [data-testid="stImage"] img {
        border-radius: 12px;
    }

    /* Tooltip */
    [data-testid="stTooltipIcon"] {
        color: #52525b !important;
    }

    /* Markdown containers */
    [data-testid="stMarkdownContainer"] {
        color: #d4d4d8 !important;
    }

    /* Button focus/active state ring removal */
    .stButton > button:focus {
        box-shadow: none !important;
        outline: none !important;
        border-color: rgba(99, 102, 241, 0.3) !important;
    }
    .stButton > button:focus:not(:focus-visible) {
        box-shadow: none !important;
    }

    /* Remove any remaining white backgrounds */
    .element-container,
    .row-widget,
    [data-testid="column"] {
        background-color: transparent !important;
    }

    /* Streamlit link styling */
    a { color: #818cf8 !important; }
    a:hover { color: #a5b4fc !important; }
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "processing" not in st.session_state:
    st.session_state.processing = False

with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <div class="sidebar-brand-icon">🚢</div>
        <div>
            <div class="sidebar-brand-text">Titanic Agent</div>
            <div class="sidebar-brand-sub">Powered by LangChain + Groq</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    @st.cache_data(ttl=300)
    def load_dataset_info():
        try:
            response = requests.get(f"{API_BASE_URL}/dataset-info", timeout=5)
            if response.status_code == 200:
                return response.json()
        except requests.exceptions.ConnectionError:
            return None
        return None

    dataset_info = load_dataset_info()

    if dataset_info:
        st.markdown(f"""
        <div class="stat-grid">
            <div class="stat-card">
                <div class="stat-number">{dataset_info['rows']}</div>
                <div class="stat-label">Passengers</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{dataset_info['columns']}</div>
                <div class="stat-label">Features</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-title">Dataset Columns</div>', unsafe_allow_html=True)
        cols_html = ""
        for col_name in dataset_info["column_names"]:
            dtype = dataset_info["dtypes"].get(col_name, "")
            cols_html += f'<span class="column-tag">{col_name} <span class="column-type">{dtype}</span></span>'
        st.markdown(f'<div style="line-height: 2.2;">{cols_html}</div>', unsafe_allow_html=True)

        st.markdown('<div class="section-title">Data Preview</div>', unsafe_allow_html=True)
        preview_df = pd.DataFrame(dataset_info["preview"])
        st.dataframe(preview_df, use_container_width=True, height=250)
    else:
        st.error("Cannot connect to the backend. Start the FastAPI server on port 8000.")

    st.markdown("""
    <div class="sidebar-footer">
        <p>Built with FastAPI · LangChain · Streamlit</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("""
<div class="hero-header">
    <div class="hero-title">Titanic Explorer</div>
    <div class="hero-subtitle">Ask questions about the Titanic passengers in plain English. Get instant insights and visualizations.</div>
</div>
""", unsafe_allow_html=True)

if not st.session_state.messages:
    example_questions = [
        "What percentage of passengers were male?",
        "Show me a histogram of passenger ages",
        "What was the average ticket fare?",
        "How many passengers embarked from each port?",
        "What was the survival rate by class?",
        "Show a bar chart of survival by gender",
    ]

    cols = st.columns(3)
    for i, question in enumerate(example_questions):
        with cols[i % 3]:
            if st.button(f"→  {question}", key=f"ex_{i}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": question})
                st.session_state.processing = True
                st.rerun()

    st.markdown("""
    <div class="empty-state">
        <div class="empty-icon">💬</div>
        <div class="empty-text">Pick a question above or type your own below</div>
    </div>
    """, unsafe_allow_html=True)

for message in st.session_state.messages:
    if message["role"] == "user":
        st.markdown(f"""
        <div class="chat-user">
            <div class="chat-user-bubble">{message["content"]}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        content = message["content"]
        content = content.replace("\n", "<br>")
        
        st.markdown(f"""
        <div class="chat-bot">
            <div class="chat-bot-avatar">🤖</div>
            <div class="chat-bot-bubble">{content}</div>
        </div>
        """, unsafe_allow_html=True)

        if message.get("chart_url"):
            try:
                chart_full_url = f"{API_BASE_URL}{message['chart_url']}"
                st.markdown('<div class="chart-container">', unsafe_allow_html=True)
                st.image(chart_full_url, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
            except Exception:
                pass

if st.session_state.processing and st.session_state.messages:
    last_msg = st.session_state.messages[-1]
    if last_msg["role"] == "user":
        thinking_placeholder = st.empty()
        thinking_placeholder.markdown("""
        <div class="thinking-indicator">
            <div class="thinking-dots">
                <div class="thinking-dot"></div>
                <div class="thinking-dot"></div>
                <div class="thinking-dot"></div>
            </div>
            <div class="thinking-text">Analyzing the Titanic data...</div>
        </div>
        """, unsafe_allow_html=True)

        try:
            response = requests.post(
                f"{API_BASE_URL}/chat",
                json={"question": last_msg["content"]},
                timeout=120,
            )

            thinking_placeholder.empty()

            if response.status_code == 200:
                data = response.json()
                bot_message = {
                    "role": "assistant",
                    "content": data["answer"],
                    "chart_url": data.get("chart_url"),
                }
                st.session_state.messages.append(bot_message)
            else:
                error_detail = response.json().get("detail", "Unknown error")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"Sorry, something went wrong: {error_detail}",
                })
        except requests.exceptions.ConnectionError:
            thinking_placeholder.empty()
            st.session_state.messages.append({
                "role": "assistant",
                "content": "Cannot connect to the backend server. Please make sure the FastAPI server is running on port 8000.",
            })
        except requests.exceptions.Timeout:
            thinking_placeholder.empty()
            st.session_state.messages.append({
                "role": "assistant",
                "content": "The request timed out. Please try a simpler question.",
            })
        except Exception as e:
            thinking_placeholder.empty()
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"An unexpected error occurred: {str(e)}",
            })

        st.session_state.processing = False
        st.rerun()

user_input = st.chat_input("Ask anything about the Titanic dataset...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    st.session_state.processing = True
    st.rerun()
