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


class TestVerboseText:
    async def test_process_text_verbose_uses_stream(self):
        """When verbosity=true, the endpoint returns SSE (text/event-stream)."""
        with patch("gateway.main.run_pipeline_stream") as mock_stream:

            async def fake_stream(env):
                result = '{"request_id":"v1","text":"ok","audio_b64":null,"error":null,"trace":null}'
                yield f"event: result\ndata: {result}\n\n"

            mock_stream.return_value = fake_stream(None)
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
                resp = await client.post("/process/text", json={"text": "hello", "verbosity": True})
            assert resp.headers["content-type"].startswith("text/event-stream")

    async def test_process_text_non_verbose_uses_json(self, mock_pipeline):
        """When verbosity=false (default), the endpoint returns JSON as before."""
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post("/process/text", json={"text": "hello", "verbosity": False})
        assert resp.status_code == 200
        assert resp.json()["text"] == "Hello!"
