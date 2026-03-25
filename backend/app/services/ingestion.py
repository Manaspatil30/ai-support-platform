from __future__ import annotations

from pathlib import Path
from typing import Any
from uuid import uuid4

import docx2txt
from bs4 import BeautifulSoup
from pypdf import PdfReader
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.enums import DocumentStatus
from app.services.embeddings import EmbeddingService
from app.services.vector_store import VectorStoreService


class IngestionService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStoreService()

    async def ingest_document(self, document_id: str) -> None:
        result = await self.session.execute(select(Document).where(Document.id == document_id))
        document = result.scalar_one_or_none()
        if document is None:
            return

        document.status = DocumentStatus.processing
        await self.session.commit()

        try:
            raw_text = self._extract_text(document.storage_path)
            chunks = self._chunk_text(raw_text, document.title)
            await self.session.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document.id))

            await self.vector_store.ensure_collection()
            vectors = await self.embedding_service.embed_many([chunk["content"] for chunk in chunks])

            for index, (chunk, vector) in enumerate(zip(chunks, vectors, strict=False)):
                vector_id = str(uuid4())
                metadata = {
                    "organization_id": document.organization_id,
                    "document_id": document.id,
                    "document_title": document.title,
                    "filename": document.filename,
                    "chunk_index": index,
                    "section": chunk["section"],
                }
                db_chunk = DocumentChunk(
                    document_id=document.id,
                    organization_id=document.organization_id,
                    chunk_index=index,
                    section=chunk["section"],
                    title=document.title,
                    content=chunk["content"],
                    metadata_json=metadata,
                    vector_id=vector_id,
                )
                self.session.add(db_chunk)
                await self.vector_store.upsert(
                    vector_id=vector_id,
                    vector=vector,
                    payload={**metadata, "content": chunk["content"]},
                )

            document.status = DocumentStatus.indexed
            document.error_message = None
            await self.session.commit()
        except Exception as exc:
            document.status = DocumentStatus.failed
            document.error_message = str(exc)
            await self.session.commit()
            raise

    def _extract_text(self, path: str) -> str:
        suffix = Path(path).suffix.lower()
        if suffix == ".pdf":
            reader = PdfReader(path)
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        if suffix == ".docx":
            return docx2txt.process(path)
        if suffix in {".txt", ".md"}:
            return Path(path).read_text(encoding="utf-8")
        if suffix in {".html", ".htm"}:
            soup = BeautifulSoup(Path(path).read_text(encoding="utf-8"), "html.parser")
            return soup.get_text(separator="\n")
        raise ValueError(f"Unsupported file type: {suffix}")

    def _chunk_text(self, text: str, title: str) -> list[dict[str, Any]]:
        normalized = " ".join(text.split())
        if not normalized:
            return [{"content": "", "section": title}]

        chunks: list[dict[str, Any]] = []
        step = max(settings.chunk_size - settings.chunk_overlap, 1)
        for index in range(0, len(normalized), step):
            content = normalized[index : index + settings.chunk_size]
            chunks.append({"content": content, "section": f"{title} section {len(chunks) + 1}"})
        return chunks
