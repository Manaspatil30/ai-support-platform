from pathlib import Path

from fastapi import HTTPException, UploadFile
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.enums import DocumentStatus, UserRole
from app.models.user import User
from app.repositories.document import DocumentRepository
from app.schemas.documents import DocumentResponse
from app.services.audit import AuditService
from app.services.storage import LocalStorageService
from app.workers.tasks import ingest_document_task

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".html", ".htm"}


class DocumentService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = DocumentRepository(session)
        self.storage = LocalStorageService()
        self.audit = AuditService(session)

    async def upload(self, file: UploadFile, current_user: User) -> DocumentResponse:
        if current_user.role not in {UserRole.admin, UserRole.support_agent}:
            raise HTTPException(status_code=403, detail="Only admins and agents can upload documents")

        suffix = Path(file.filename or "").suffix.lower()
        if suffix not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail="Unsupported file type")

        storage_path = await self.storage.save_upload(file, current_user.organization_id)
        document = Document(
            organization_id=current_user.organization_id,
            uploaded_by_id=current_user.id,
            filename=file.filename or "upload",
            content_type=file.content_type or "application/octet-stream",
            storage_path=storage_path,
            title=Path(file.filename or "Untitled").stem,
            status=DocumentStatus.uploaded,
        )
        self.session.add(document)
        await self.session.flush()
        await self.audit.log(
            action="document.uploaded",
            entity_type="document",
            entity_id=document.id,
            actor_id=current_user.id,
            organization_id=current_user.organization_id,
            payload={"filename": document.filename},
        )
        await self.session.commit()
        ingest_document_task.delay(document.id)
        await self.session.refresh(document)
        return DocumentResponse.model_validate(document, from_attributes=True)

    async def list_documents(self, organization_id: str) -> list[DocumentResponse]:
        documents = await self.repo.list_for_org(organization_id)
        return [DocumentResponse.model_validate(document, from_attributes=True) for document in documents]

    async def reindex(self, organization_id: str, document_id: str) -> None:
        document = await self.repo.get_for_org(organization_id, document_id)
        if document is None:
            raise HTTPException(status_code=404, detail="Document not found")
        document.status = DocumentStatus.uploaded
        await self.session.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document.id))
        await self.session.commit()
        ingest_document_task.delay(document.id)

    async def delete(self, organization_id: str, document_id: str) -> None:
        document = await self.repo.get_for_org(organization_id, document_id)
        if document is None:
            raise HTTPException(status_code=404, detail="Document not found")
        await self.session.delete(document)
        await self.session.commit()
