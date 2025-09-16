import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_ping_db():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/ping-db")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "Database connection successful" in data["message"]
