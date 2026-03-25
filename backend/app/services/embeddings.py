from openai import AsyncOpenAI

from app.core.config import settings


class EmbeddingService:
    def __init__(self) -> None:
        self.client = AsyncOpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    async def embed_many(self, texts: list[str]) -> list[list[float]]:
        if self.client is None:
            return [[0.0] * settings.embedding_dimensions for _ in texts]
        response = await self.client.embeddings.create(model=settings.openai_embedding_model, input=texts)
        return [item.embedding for item in response.data]

    async def embed_one(self, text: str) -> list[float]:
        return (await self.embed_many([text]))[0]
