import asyncio

from app.db.session import AsyncSessionLocal
from app.services.ingestion import IngestionService
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.ingest_document_task")
def ingest_document_task(document_id: str) -> None:
    asyncio.run(_run_ingestion(document_id))


async def _run_ingestion(document_id: str) -> None:
    async with AsyncSessionLocal() as session:
        await IngestionService(session).ingest_document(document_id)
