from pydantic import BaseModel

from app.models.enums import TicketStatus
from app.schemas.common import TimestampedResponse


class TicketCreateRequest(BaseModel):
    conversation_id: str | None = None
    subject: str
    description: str


class TicketUpdateRequest(BaseModel):
    status: TicketStatus | None = None
    assigned_to_id: str | None = None
    resolution: str | None = None


class TicketResponse(TimestampedResponse):
    organization_id: str
    conversation_id: str | None
    created_by_id: str
    assigned_to_id: str | None
    subject: str
    status: TicketStatus
    description: str
    resolution: str | None


class TicketListResponse(BaseModel):
    items: list[TicketResponse]
