from pydantic import BaseModel, Field

from app.schemas.chat import ChatMessageResponse
from app.schemas.common import TimestampedResponse


class ConversationResponse(TimestampedResponse):
    organization_id: str
    customer_id: str
    title: str
    messages: list[ChatMessageResponse] = Field(default_factory=list)


class ConversationListResponse(BaseModel):
    items: list[ConversationResponse]
