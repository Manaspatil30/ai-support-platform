import pytest


@pytest.mark.asyncio
async def test_register_and_login(client):
    register_response = await client.post(
        "/api/v1/auth/register",
        json={
            "organization_name": "Test Org",
            "full_name": "Admin User",
            "email": "admin@test.dev",
            "password": "password123",
            "role": "admin",
        },
    )
    assert register_response.status_code == 200
    assert register_response.json()["user"]["email"] == "admin@test.dev"

    login_response = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@test.dev", "password": "password123"},
    )
    assert login_response.status_code == 200
    assert login_response.json()["access_token"]
