from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AI Support Platform"
    api_v1_prefix: str = "/api/v1"
    secret_key: str = "change-me"
    access_token_expire_minutes: int = 60 * 24
    algorithm: str = "HS256"
    database_url: str = "postgresql+psycopg://postgres:postgres@postgres:5432/ai_support"
    redis_url: str = "redis://redis:6379/0"
    qdrant_url: str = "http://qdrant:6333"
    qdrant_collection: str = "support_kb"
    openai_api_key: str = ""
    openai_chat_model: str = "gpt-4.1-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536
    chunk_size: int = 800
    chunk_overlap: int = 120
    rerank_top_k: int = 6
    retrieval_top_k: int = 10
    max_upload_size_mb: int = 25
    storage_path: str = "storage"
    rate_limit_per_minute: int = 30
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    use_langgraph: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
