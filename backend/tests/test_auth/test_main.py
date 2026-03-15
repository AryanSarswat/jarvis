"""Tests for auth.main."""

from auth.main import app
from httpx import ASGITransport, AsyncClient


class TestAuthEndpoints:
    async def test_health(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    async def test_verify(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post("/verify", json={"request_id": "r1", "payload": {"text": "hi"}})
        assert resp.status_code == 200
        data = resp.json()
        assert data["authenticated"] is True
        assert data["auth_level"] == "owner"
