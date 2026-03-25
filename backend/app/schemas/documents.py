from pydantic import BaseModel

from app.models.enums import DocumentStatus
from app.schemas.common import TimestampedResponse


class DocumentResponse(TimestampedResponse):
    organization_id: str
    uploaded_by_id: str
    filename: str
    content_type: str
    storage_path: str
    title: str
    status: DocumentStatus
    error_message: str | None = None


class DocumentListResponse(BaseModel):
    items: list[DocumentResponse]


class ReindexResponse(BaseModel):
    document_id: str
    status: str
