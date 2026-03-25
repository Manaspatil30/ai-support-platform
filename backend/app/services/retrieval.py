from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.document_chunk import DocumentChunk
from app.services.embeddings import EmbeddingService
from app.services.vector_store import VectorStoreService


class RetrievalService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStoreService()

    async def retrieve(self, *, question: str, organization_id: str) -> list[dict]:
        query_vector = await self.embedding_service.embed_one(question)
        hits = await self.vector_store.search(query_vector, organization_id, settings.retrieval_top_k)
        if not hits:
            return []

        vector_ids = [str(hit["vector_id"]) for hit in hits]
        result = await self.session.execute(
            select(DocumentChunk).where(DocumentChunk.vector_id.in_(vector_ids))  # type: ignore[attr-defined]
        )
        chunks = {chunk.vector_id: chunk for chunk in result.scalars().all()}

        ranked: list[dict] = []
        for hit in hits[: settings.rerank_top_k]:
            chunk = chunks.get(str(hit["vector_id"]))
            if chunk is None:
                continue
            ranked.append(
                {
                    "chunk_id": chunk.id,
                    "document_id": chunk.document_id,
                    "title": chunk.title,
                    "section": chunk.section,
                    "snippet": chunk.content[:280],
                    "content": chunk.content,
                    "score": float(hit["score"]),
                }
            )
        return ranked

    def confidence_score(self, contexts: list[dict]) -> float:
        if not contexts:
            return 0.0
        top_scores = [item["score"] for item in contexts[:3]]
        return round(min(sum(top_scores) / max(len(top_scores), 1), 0.99), 3)
