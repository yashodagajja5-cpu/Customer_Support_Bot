
from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(
        ...,
        min_length=1,
        max_length=4000
    )


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Customer support question"
    )

    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=20
    )


class ChatResponse(BaseModel):
    success: bool
    question: str
    answer: str
    sources: list[dict] = Field(default_factory=list)
