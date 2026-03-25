import pytest

from app.services.retrieval import RetrievalService


@pytest.mark.asyncio
async def test_confidence_score(session_factory):
    async with session_factory() as session:
        service = RetrievalService(session)
        confidence = service.confidence_score(
            [{"score": 0.9}, {"score": 0.7}, {"score": 0.5}]
        )
        assert confidence == pytest.approx(0.7, abs=0.001)
