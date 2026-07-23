import pytest
from httpx import AsyncClient, ASGITransport
import sys
import os

# Adjust path so we can import from apps.backend
sys.path.append(os.path.join(os.path.dirname(__file__), "../../apps/backend"))
from main import app


@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    assert response.json() == {"data": "OK", "errors": None, "meta": None}


@pytest.mark.asyncio
async def test_register_invalid_email():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.post(
            "/api/v1/auth/register",
            json={"name": "Test", "email": "not-an-email", "password": "Password123!"},
        )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_invalid_credentials():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.post(
            "/api/v1/auth/login",
            json={"email": "nonexistent@test.com", "password": "WrongPassword123!"},
        )
    # Should be 401 or 400, but definitely NOT 500 (Internal Server Error)
    assert response.status_code in [400, 401, 404]
