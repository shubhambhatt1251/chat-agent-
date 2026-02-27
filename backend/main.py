import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from dotenv import load_dotenv

load_dotenv(os.path.join(BASE_DIR, ".env"))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.schemas import ChatRequest, ChatResponse, HealthResponse
from agent.titanic_agent import query_titanic, get_dataset_info

if not os.environ.get("GROQ_API_KEY"):
    print("WARNING: GROQ_API_KEY is not set. Create a .env file with your key.")

CHARTS_DIR = os.path.join(BASE_DIR, "charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

app = FastAPI(
    title="Titanic Chat Agent API",
    description="A LangChain-powered chatbot that answers questions about the Titanic dataset",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(status="ok", dataset_loaded=True)


@app.get("/dataset-info")
def dataset_info():
    try:
        info = get_dataset_info()
        return info
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        result = query_titanic(request.question)

        chart_url = None
        if result.get("chart_path") and os.path.exists(result["chart_path"]):
            chart_filename = os.path.basename(result["chart_path"])
            chart_url = f"/charts/{chart_filename}"

        return ChatResponse(
            answer=result["answer"],
            chart_url=chart_url,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing your question: {str(e)}"
        )


app.mount("/charts", StaticFiles(directory=CHARTS_DIR), name="charts")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
