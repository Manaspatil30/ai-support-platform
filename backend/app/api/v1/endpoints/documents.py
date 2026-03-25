from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_session, require_roles
from app.models.user import User
from app.schemas.common import APIMessage
from app.schemas.documents import DocumentListResponse, DocumentResponse, ReindexResponse
from app.services.documents import DocumentService

router = APIRouter()


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles("admin", "support_agent")),
) -> DocumentResponse:
    return await DocumentService(session).upload(file, current_user)


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> DocumentListResponse:
    items = await DocumentService(session).list_documents(current_user.organization_id)
    return DocumentListResponse(items=items)


@router.post("/{document_id}/reindex", response_model=ReindexResponse)
async def reindex_document(
    document_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles("admin", "support_agent")),
) -> ReindexResponse:
    await DocumentService(session).reindex(current_user.organization_id, document_id)
    return ReindexResponse(document_id=document_id, status="queued")


@router.delete("/{document_id}", response_model=APIMessage)
async def delete_document(
    document_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles("admin")),
) -> APIMessage:
    await DocumentService(session).delete(current_user.organization_id, document_id)
    return APIMessage(message="Document deleted")
