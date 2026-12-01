
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Customer support question"
    )


class ChatResponse(BaseModel):
    success: bool
    question: str
    answer: str
    sources: list[dict] = []
