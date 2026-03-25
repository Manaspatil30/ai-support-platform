from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document


class DocumentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_for_org(self, organization_id: str) -> list[Document]:
        result = await self.session.execute(
            select(Document).where(Document.organization_id == organization_id).order_by(Document.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_for_org(self, organization_id: str, document_id: str) -> Document | None:
        result = await self.session.execute(
            select(Document).where(
                Document.organization_id == organization_id,
                Document.id == document_id,
            )
        )
        return result.scalar_one_or_none()
