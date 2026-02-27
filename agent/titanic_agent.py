import os
import uuid
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from langchain_groq import ChatGroq
from langchain_experimental.agents import create_pandas_dataframe_agent

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "titanic.csv")
CHARTS_DIR = os.path.join(BASE_DIR, "charts")

os.makedirs(CHARTS_DIR, exist_ok=True)

if os.path.exists(DATA_PATH):
    df = pd.read_csv(DATA_PATH)
else:
    try:
        _df = sns.load_dataset("titanic")
        _df.insert(0, "PassengerId", range(1, len(_df) + 1))
        col_map = {
            "survived": "Survived", "pclass": "Pclass", "sex": "Sex",
            "age": "Age", "sibsp": "SibSp", "parch": "Parch",
            "fare": "Fare", "embarked": "Embarked",
        }
        _df = _df.rename(columns=col_map)
        os.makedirs(os.path.dirname(DATA_PATH), exist_ok=True)
        _df.to_csv(DATA_PATH, index=False)
        df = _df
    except Exception:
        raise FileNotFoundError(
            f"Titanic dataset not found at {DATA_PATH}. "
            "Run `python setup_data.py` first."
        )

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
5. For ANY visualization request, you MUST invoke the `python_repl_ast` tool to execute the python code. NEVER just type the code in your final answer. The code you send to the tool must use this EXACT pattern:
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


def query_titanic(question: str) -> dict:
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
    
    return {
        "answer": answer,
        "chart_path": chart_path,
    }


def get_dataset_info() -> dict:
    import json
    import math
    
    preview_records = df.head(10).to_dict(orient="records")
    clean_records = []
    for record in preview_records:
        clean_record = {}
        for k, v in record.items():
            if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
                clean_record[k] = None
            else:
                clean_record[k] = v
        clean_records.append(clean_record)
    
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns),
        "preview": clean_records,
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
    }
