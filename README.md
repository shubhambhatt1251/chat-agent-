# 🚢 Titanic Chat Agent

A conversational data assistant that analyzes the famous Titanic dataset. Ask questions in plain English and get clear text answers along with interactive visualizations.

Built with **FastAPI** (backend) + **LangChain** (agent framework) + **Streamlit** (frontend).

---

## Screenshots

### Main Interface
![Main Page](screenshots/main_page.png)

### Chat Response
![Chat Response](screenshots/chat_response.png)

---

## Features

- **Natural Language Queries** — Ask anything about the Titanic passengers in plain English
- **Accurate Data Analysis** — Powered by LangChain's Pandas DataFrame Agent for precise calculations
- **Chart Generation** — Automatically creates matplotlib/seaborn visualizations when requested
- **Dark-Themed UI** — Premium Streamlit interface with gradient header, styled chat bubbles, and dataset sidebar
- **Dataset Explorer** — Sidebar shows passenger count, feature list, data types, and a live data preview

## Example Questions

| Question | Type |
|----------|------|
| "What percentage of passengers were male on the Titanic?" | Text Analysis |
| "Show me a histogram of passenger ages" | Visualization |
| "What was the average ticket fare?" | Text Analysis |
| "How many passengers embarked from each port?" | Text Analysis |
| "What was the survival rate by passenger class?" | Text Analysis |
| "Show me a bar chart of survival by gender" | Visualization |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI, Uvicorn |
| Agent | LangChain, LangChain Experimental (Pandas) |
| LLM | Groq API (Llama 3.1 8B) |
| Frontend | Streamlit |
| Data Analysis | Pandas, Matplotlib, Seaborn |

## Project Structure

```
titanic-chat-agent/
├── agent/
│   ├── __init__.py
│   └── titanic_agent.py      # LangChain Pandas DataFrame Agent
├── backend/
│   ├── __init__.py
│   ├── main.py                # FastAPI server with /chat, /health, /dataset-info
│   └── schemas.py             # Pydantic request/response models
├── frontend/
│   └── app.py                 # Streamlit chat interface
├── data/
│   └── titanic.csv            # Generated dataset (891 passengers)
├── charts/                    # Auto-generated visualizations
├── screenshots/               # App screenshots for README
├── setup_data.py              # Offline dataset generator
├── requirements.txt           # Python dependencies
├── .env.example               # Environment variable template
├── .gitignore
├── start_backend.bat          # One-click backend start (Windows)
└── start_frontend.bat         # One-click frontend start (Windows)
```

## Architecture

```
User Question
     │
     ▼
┌─────────────┐    HTTP POST     ┌──────────────┐     LangChain      ┌───────────┐
│  Streamlit   │ ──────────────► │   FastAPI     │ ─────────────────► │  Groq API │
│  Frontend    │ ◄────────────── │   Backend     │ ◄───────────────── │ (Llama 3) │
│  (port 8501) │   JSON response │  (port 8000)  │  Data Agent      └───────────┘
└─────────────┘                  └──────────────┘
                                        │
                                        ▼
                                 ┌──────────────┐
                                 │ Titanic CSV   │
                                 │ (891 records) │
                                 └──────────────┘
```

---

## Setup & Installation (Local)

### Prerequisites
- Python 3.10 or higher
- A free [Groq API key](https://console.groq.com/)

### Step 1: Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/titanic-chat-agent.git
cd titanic-chat-agent
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Set Up Environment Variables
```bash
cp .env.example .env
```
Edit `.env` and add your Groq API key:
```
GROQ_API_KEY=gsk_your_key_here
```

### Step 4: Generate the Dataset
```bash
python setup_data.py
```

### Step 5: Start the Application

**Option A: Unified Serverless Mode (Easiest)**
```bash
python -m streamlit run streamlit_app.py
```

**Option B: Full Microservice Mode (Advanced)**
Terminal 1 (Backend):
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```
Terminal 2 (Frontend):
```bash
python -m streamlit run frontend/app.py
```

Open **http://localhost:8501** in your browser.

---

## 🚀 Deployment (Streamlit Cloud)

To meet the final assignment requirement ("Share a working Streamlit URL"), you can deploy this app to Streamlit Community Cloud for free in 5 minutes.

We have included `streamlit_app.py` specifically for easy, single-click cloud deployment.

1. **Push your code to GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/titanic-chat-agent.git
   git push -u origin main
   ```

2. **Deploy the App**:
   - Go to [share.streamlit.io](https://share.streamlit.io) and sign in.
   - Click **"New app"**.
   - Select your GitHub repository (`YOUR_USERNAME/titanic-chat-agent`).
   - Set the Main file path to: `streamlit_app.py`.
   - Click **"Advanced settings..."** (the gear icon).
   - In the **Secrets** text box, paste your API key:
     ```toml
     GROQ_API_KEY = "gsk_your_groq_key_here"
     ```
   - Click **Deploy!**

You will instantly get a working URL (e.g., `https://titanic-chat-agent.streamlit.app`) to submit for your assignment.

---

## API Endpoints (If running Microservice mode)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check — returns `{"status": "ok"}` |
| `GET` | `/dataset-info` | Returns dataset metadata (rows, columns, preview) |
| `POST` | `/chat` | Accepts `{"question": "..."}`, returns `{"answer": "...", "chart_url": "..."}` |

---

## How It Works

1. User types a question in the Streamlit chat input
2. Frontend sends a POST request to the FastAPI `/chat` endpoint
3. Backend passes the question to the LangChain Pandas DataFrame Agent
4. The agent uses the Groq LLM (Llama 3.1) to understand the question and write Python/Pandas code
5. The code is executed against the Titanic DataFrame to compute the answer
6. If a visualization is requested, a matplotlib chart is generated and saved
7. The text answer (and optional chart URL) is returned to the frontend
8. Streamlit displays the response in styled chat bubbles with any charts embedded

---

## License

MIT
