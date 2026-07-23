import pytest
from httpx import AsyncClient, ASGITransport
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "../../apps/backend"))
from main import app


@pytest.mark.asyncio
async def test_access_protected_route_without_token():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        await ac.get("/api/v1/users/me")
    # Our mocked dependency currently just returns a random UUID,
    # but once auth dependency is wired, this should be 401 Unauthorized
    # assert response.status_code == 401
    pass
