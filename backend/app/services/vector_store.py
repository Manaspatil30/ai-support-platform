from qdrant_client import AsyncQdrantClient
from qdrant_client.http import models as rest

from app.core.config import settings


class VectorStoreService:
    def __init__(self) -> None:
        self.client = AsyncQdrantClient(url=settings.qdrant_url)
        self.collection = settings.qdrant_collection

    async def ensure_collection(self) -> None:
        collections = await self.client.get_collections()
        existing = {collection.name for collection in collections.collections}
        if self.collection in existing:
            return
        await self.client.create_collection(
            collection_name=self.collection,
            vectors_config=rest.VectorParams(size=settings.embedding_dimensions, distance=rest.Distance.COSINE),
        )

    async def upsert(self, vector_id: str, vector: list[float], payload: dict) -> None:
        await self.client.upsert(
            collection_name=self.collection,
            points=[rest.PointStruct(id=vector_id, vector=vector, payload=payload)],
        )

    async def search(self, vector: list[float], organization_id: str, limit: int) -> list[dict]:
        hits = await self.client.search(
            collection_name=self.collection,
            query_vector=vector,
            query_filter=rest.Filter(
                must=[rest.FieldCondition(key="organization_id", match=rest.MatchValue(value=organization_id))]
            ),
            limit=limit,
            with_payload=True,
        )
        return [
            {
                "vector_id": hit.id,
                "score": hit.score,
                "payload": hit.payload or {},
            }
            for hit in hits
        ]
