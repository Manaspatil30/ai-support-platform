import pytest


async def _register_customer(client):
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "organization_name": "Chat Org",
            "full_name": "Customer User",
            "email": "chat@test.dev",
            "password": "password123",
            "role": "customer",
        },
    )
    return response.json()["access_token"]


@pytest.mark.asyncio
async def test_chat_query_flow(client, monkeypatch):
    token = await _register_customer(client)

    async def fake_retrieve(self, *, question: str, organization_id: str):
        return [
            {
                "chunk_id": "chunk-1",
                "document_id": "doc-1",
                "title": "Billing FAQ",
                "section": "Invoices",
                "snippet": "Invoices are available in Billing settings.",
                "content": "Invoices are available in Billing settings.",
                "score": 0.92,
            }
        ]

    async def fake_answer_question(self, *, question: str, contexts: list[dict]) -> str:
        return "You can download invoices from Billing settings."

    monkeypatch.setattr("app.services.chat.RetrievalService.retrieve", fake_retrieve)
    monkeypatch.setattr("app.services.chat.LLMService.answer_question", fake_answer_question)

    response = await client.post(
        "/api/v1/chat/query",
        headers={"Authorization": f"Bearer {token}"},
        json={"question": "Where can I download invoices?"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["answer"]["content"] == "You can download invoices from Billing settings."
    assert payload["answer"]["citations"][0]["title"] == "Billing FAQ"
