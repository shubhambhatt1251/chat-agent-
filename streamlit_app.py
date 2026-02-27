import streamlit as st
import pandas as pd
import os
import uuid
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from langchain_groq import ChatGroq
from langchain_experimental.agents import create_pandas_dataframe_agent

st.set_page_config(
    page_title="Titanic Chat Agent",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="expanded",
)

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
    .stApp { background: #09090b; }
    [data-testid="stSidebar"] {
        background: #0c0c0f;
        border-right: 1px solid rgba(255,255,255,0.06);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #a1a1aa; }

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

    /* ========== SIDEBAR STATS ========== */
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
    }

    /* ========== CHART & INPUT ========== */
    .chart-container {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.06);
        margin: 0.75rem 0;
    }
    [data-testid="stChatInput"] > div {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 16px !important;
    }

    /* ========== NUCLEAR DARK MODE OVERRIDES ========== */
    .main .block-container, [data-testid="stAppViewContainer"], [data-testid="stHeader"],
    [data-testid="stBottomBlockContainer"], .stApp > header, .stApp > div {
        background-color: #09090b !important;
        color: #d4d4d8 !important;
    }
    section[data-testid="stSidebar"] > div:first-child, [data-testid="stSidebarContent"] {
        background-color: #0c0c0f !important;
    }
    [data-testid="stDataFrame"], [data-testid="stDataFrame"] > div, .stDataFrame {
        background-color: #0c0c0f !important;
        border-color: rgba(255,255,255,0.06) !important;
    }
    [data-testid="stDataFrame"] iframe {
        filter: invert(0.93) hue-rotate(180deg) !important;
        border-radius: 10px !important;
    }
    p, span, li, td, th, label, div { color: inherit; }
    h1, h2, h3, h4, h5, h6 { color: #f4f4f5 !important; }
    [data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {
        background-color: #09090b !important;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    data_path = "data/titanic.csv"
    if os.path.exists(data_path):
        return pd.read_csv(data_path)
    
    df = sns.load_dataset("titanic")
    df.insert(0, "PassengerId", range(1, len(df) + 1))
    col_map = {
        "survived": "Survived", "pclass": "Pclass", "sex": "Sex",
        "age": "Age", "sibsp": "SibSp", "parch": "Parch",
        "fare": "Fare", "embarked": "Embarked",
    }
    df = df.rename(columns=col_map)
    os.makedirs(os.path.dirname(data_path), exist_ok=True)
    df.to_csv(data_path, index=False)
    return df

df = load_data()

CHARTS_DIR = "charts"
os.makedirs(CHARTS_DIR, exist_ok=True)
sns.set_theme(style="darkgrid", palette="muted")

AGENT_PREFIX = """You are a friendly and knowledgeable data analyst specializing in the Titanic dataset. 
You have access to a pandas DataFrame called `df` containing Titanic passenger data.

The DataFrame columns are: {columns}

Here are the first few rows:
{df_head}

Guidelines:
1. Always give clear, conversational text answers with specific numbers and percentages.
2. Round percentages to 2 decimal places and fares to 2 decimal places.
3. When the user asks for a visualization (histogram, bar chart, pie chart, plot, etc.), 
   you MUST generate the chart using matplotlib/seaborn.
4. For ANY visualization request, you MUST invoke the `python_repl_ast` tool to execute the python code. NEVER just type the code in your final answer. The code you send to the tool must use this EXACT pattern:
   ```python
   import matplotlib
   matplotlib.use('Agg')
   import matplotlib.pyplot as plt
   import seaborn as sns
   plt.rcParams.update({{
       'figure.facecolor': '#0e1117',
       'axes.facecolor': '#1a1d23',
       'axes.edgecolor': '#3d4250',
       'axes.labelcolor': '#e0e0e0',
       'text.color': '#e0e0e0',
       'xtick.color': '#b0b0b0',
       'ytick.color': '#b0b0b0',
       'grid.color': '#2a2d35',
       'grid.alpha': 0.5,
   }})
   fig, ax = plt.subplots(figsize=(10, 6))
   # ... your plotting code here using df ...
   plt.title("Your Title", fontsize=16, fontweight='bold')
   plt.tight_layout()
   chart_path = r"{charts_dir}" + "/" + "{chart_id}" + ".png"
   plt.savefig(chart_path, dpi=150, bbox_inches='tight', facecolor='#0e1117')
   plt.close()
   print(f"CHART_SAVED:{{chart_path}}")
   ```
5. Use vibrant colors for chart elements (seaborn palettes or custom hex colors).
6. Always include a descriptive title and axis labels on charts.
7. After using the `python_repl_ast` tool to generate the chart, also provide a text summary of what the chart shows.
8. If the question asks for a specific chart type (e.g. pie chart), you MUST draw exactly that type (e.g. use `plt.pie()` or `df.plot.pie()`), do NOT fallback to a bar chart.
9. Be friendly and engaging in your responses!
10. CRITICAL: Your Final Answer MUST ONLY contain the human-readable text summary. DO NOT output any raw Python code, reasoning logic, thought processes, or CHART_SAVED print logs in the final user-facing answer!
"""

def query_agent(question: str):
    chart_id = str(uuid.uuid4())[:8]
    prefix = AGENT_PREFIX.format(
        charts_dir=CHARTS_DIR.replace("\\", "/"),
        chart_id=chart_id,
        columns=", ".join(df.columns.tolist()),
        df_head=df.head(5).to_string(),
    )
    
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0,
    )
    
    agent = create_pandas_dataframe_agent(
        llm,
        df,
        agent_type="tool-calling",
        prefix=prefix,
        suffix="",
        verbose=True,
        allow_dangerous_code=True,
        return_intermediate_steps=True,
        include_df_in_prompt=False,
    )
    
    result = agent.invoke({"input": question})
    raw_output = result.get("output", "I couldn't process that question. Please try again.")
    
    chart_path = None
    expected_chart = os.path.join(CHARTS_DIR, f"{chart_id}.png")
    
    intermediate_steps = result.get("intermediate_steps", [])
    for step in intermediate_steps:
        if len(step) >= 2:
            step_output = str(step[1])
            if "CHART_SAVED:" in step_output:
                saved_path = step_output.split("CHART_SAVED:")[-1].split("\n")[0].strip()
                if os.path.exists(saved_path):
                    chart_path = saved_path
                    break
                    
    import re
    if chart_path is None and "CHART_SAVED:" in raw_output:
        match = re.search(r'CHART_SAVED:([^\n]+)', raw_output)
        if match:
            saved_path = match.group(1).strip()
            if os.path.exists(saved_path):
                chart_path = saved_path
    
    if chart_path is None and os.path.exists(expected_chart):
        chart_path = expected_chart
    
    if chart_path is None:
        for f in os.listdir(CHARTS_DIR):
            if chart_id in f:
                chart_path = os.path.join(CHARTS_DIR, f)
                break

    answer = raw_output
    answer = re.sub(r'```python.*?```', '', answer, flags=re.DOTALL)
    answer = re.sub(r'```.*?```', '', answer, flags=re.DOTALL)
    answer = re.sub(r'CHART_SAVED:[^\n]*', '', answer)
    answer = answer.strip()
        
    return answer, chart_path


if "messages" not in st.session_state:
    st.session_state.messages = []
if "processing" not in st.session_state:
    st.session_state.processing = False

with st.sidebar:
    st.markdown("""
    <div style="display:flex; align-items:center; gap:10px; padding:0.5rem 0 1.25rem 0;">
        <div style="width:40px; height:40px; border-radius:12px; background:linear-gradient(135deg, #4f46e5 0%, #6366f1 100%); display:flex; align-items:center; justify-content:center; font-size:1.2rem;">🚢</div>
        <div>
            <div style="font-size:1.1rem; font-weight:700; color:#f4f4f5;">Titanic Agent</div>
            <div style="font-size:0.7rem; color:#52525b;">LangChain + Groq</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="stat-grid">
        <div class="stat-card">
            <div class="stat-number">{len(df)}</div>
            <div class="stat-label">Passengers</div>
        </div>
        <div class="stat-card">
            <div class="stat-number">{len(df.columns)}</div>
            <div class="stat-label">Features</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div style="font-size:0.7rem; color:#52525b; text-transform:uppercase; letter-spacing:0.1em; font-weight:600; margin:1.5rem 0 0.75rem 0; padding-bottom:0.5rem; border-bottom:1px solid rgba(255,255,255,0.04);">Data Preview</div>', unsafe_allow_html=True)
    st.dataframe(df.head(20), use_container_width=True, height=350)

st.markdown("""
<div class="hero-header">
    <div class="hero-title">Titanic Explorer</div>
    <div class="hero-subtitle">Ask questions about the Titanic passengers in plain English.</div>
</div>
""", unsafe_allow_html=True)

if not st.session_state.messages:
    example_questions = [
        "What percentage of passengers were male on the Titanic?",
        "Show me a histogram of passenger ages",
        "What was the average ticket fare?",
        "How many passengers embarked from each port?",
        "What was the survival rate by passenger class?",
        "Show me a bar chart of survival by gender",
    ]
    cols = st.columns(3)
    for i, question in enumerate(example_questions):
        with cols[i % 3]:
            if st.button(f"→  {question}", key=f"ex_{i}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": question})
                st.session_state.processing = True
                st.rerun()

for message in st.session_state.messages:
    if message["role"] == "user":
        st.markdown(f'<div class="chat-user"><div class="chat-user-bubble">{message["content"]}</div></div>', unsafe_allow_html=True)
    else:
        content = message["content"].replace("\n", "<br>")
        st.markdown(f'<div class="chat-bot"><div class="chat-bot-avatar">🤖</div><div class="chat-bot-bubble">{content}</div></div>', unsafe_allow_html=True)
        if message.get("chart_path"):
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.image(message["chart_path"], use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

if st.session_state.processing and st.session_state.messages:
    last_msg = st.session_state.messages[-1]["content"]
    
    with st.spinner("Analyzing Titanic data..."):
        try:
            answer, chart_path = query_agent(last_msg)
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "chart_path": chart_path
            })
        except Exception as e:
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Sorry, an error occurred: {str(e)}"
            })
    
    st.session_state.processing = False
    st.rerun()

user_input = st.chat_input("Ask anything about the Titanic dataset...")
if user_input:
    if not os.environ.get("GROQ_API_KEY"):
        st.error("Please add your GROQ_API_KEY to the environment variables or Streamlit secrets.")
    else:
        st.session_state.messages.append({"role": "user", "content": user_input})
        st.session_state.processing = True
        st.rerun()
