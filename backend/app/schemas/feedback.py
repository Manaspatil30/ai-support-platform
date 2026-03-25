from pydantic import BaseModel

from app.models.enums import FeedbackValue


class FeedbackCreateRequest(BaseModel):
    message_id: str
    value: FeedbackValue
    comment: str | None = None
