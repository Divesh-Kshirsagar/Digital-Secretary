import pytest
from httpx import AsyncClient, ASGITransport
import sys
import os

# Adjust path so we can import from apps.backend
sys.path.append(os.path.join(os.path.dirname(__file__), "../../apps/backend"))
from main import app


@pytest.mark.asyncio
async def test_admin_redirects_unauthenticated_to_login():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.get("/admin/", follow_redirects=True)
    assert response.status_code == 200
    assert "login" in str(response.url)
    assert "Login" in response.text
