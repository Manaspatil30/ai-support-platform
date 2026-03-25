from io import BytesIO

import pytest


async def _register_admin(client):
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "organization_name": "Docs Org",
            "full_name": "Docs Admin",
            "email": "docs@test.dev",
            "password": "password123",
            "role": "admin",
        },
    )
    return response.json()["access_token"]


@pytest.mark.asyncio
async def test_document_upload(client, monkeypatch):
    token = await _register_admin(client)

    class DummyTask:
        @staticmethod
        def delay(document_id: str) -> None:
            assert document_id

    monkeypatch.setattr("app.services.documents.ingest_document_task", DummyTask())

    response = await client.post(
        "/api/v1/documents/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("policy.txt", BytesIO(b"reset password instructions"), "text/plain")},
    )

    assert response.status_code == 200
    assert response.json()["filename"] == "policy.txt"
