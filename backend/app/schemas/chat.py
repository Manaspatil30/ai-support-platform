from pydantic import BaseModel, Field

from app.models.enums import MessageRole
from app.schemas.common import TimestampedResponse


class Citation(BaseModel):
    chunk_id: str
    document_id: str
    title: str | None = None
    section: str | None = None
    snippet: str
    score: float


class ChatQueryRequest(BaseModel):
    conversation_id: str | None = None
    question: str = Field(min_length=3)


class ChatMessageResponse(TimestampedResponse):
    conversation_id: str
    role: MessageRole
    content: str
    citations: list[Citation] = Field(default_factory=list)
    confidence_score: float | None = None
    latency_ms: float | None = None


class ChatQueryResponse(BaseModel):
    conversation_id: str
    answer: ChatMessageResponse
    escalated: bool = False
    ticket_id: str | None = None
    clarification_question: str | None = None
