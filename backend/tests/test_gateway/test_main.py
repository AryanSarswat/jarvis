"""Tests for gateway.main."""

from unittest.mock import AsyncMock, patch

import pytest
from gateway.main import app
from httpx import ASGITransport, AsyncClient
from jarvis_common.models import PipelineResponse


@pytest.fixture
def mock_pipeline():
    resp = PipelineResponse(request_id="test1", text="Hello!")
    with patch("gateway.main.run_pipeline", new_callable=AsyncMock, return_value=resp) as mock:
        yield mock


class TestHealth:
    async def test_health(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


class TestProcessText:
    async def test_process_text(self, mock_pipeline):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post("/process/text", json={"text": "hello"})
        assert resp.status_code == 200
        assert resp.json()["text"] == "Hello!"
        mock_pipeline.assert_called_once()


class TestProcessFull:
    async def test_process_full(self, mock_pipeline):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post(
                "/process",
                json={
                    "request_id": "r1",
                    "payload": {"text": "hello"},
                },
            )
        assert resp.status_code == 200
        mock_pipeline.assert_called_once()


class TestWebSocket:
    async def test_ws_not_implemented(self):
        from starlette.testclient import TestClient

        client = TestClient(app)
        with client.websocket_connect("/ws/stream") as ws:
            data = ws.receive_json()
            assert "not yet implemented" in data["status"]
