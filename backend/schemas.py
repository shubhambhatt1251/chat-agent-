from pydantic import BaseModel, Field
from typing import Optional


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        description="Natural language question about the Titanic dataset",
        min_length=1,
        max_length=1000,
        examples=["What percentage of passengers were male on the Titanic?"],
    )


class ChatResponse(BaseModel):
    answer: str = Field(
        ...,
        description="Text answer to the user's question",
    )
    chart_url: Optional[str] = Field(
        None,
        description="URL to the generated chart image, if applicable",
    )


class HealthResponse(BaseModel):
    status: str = "ok"
    dataset_loaded: bool = True
