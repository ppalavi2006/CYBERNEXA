from typing import Literal

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)
    mode: Literal["base", "lora", "mock"] | None = None


class Source(BaseModel):
    title: str
    url: str


class ChatResponse(BaseModel):
    reply: str
    model_id: str
    latency_ms: float
    sources: list[Source] = Field(default_factory=list)