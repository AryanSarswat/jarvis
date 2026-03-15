"""Tests for output_composer.main."""

from unittest.mock import AsyncMock, patch

from httpx import ASGITransport, AsyncClient
from output_composer.main import app


class TestOutputComposerEndpoints:
    async def test_health(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    @patch("output_composer.main.synthesize", new_callable=AsyncMock, return_value=b"wav data")
    async def test_deliver_with_tts(self, mock_synth):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post(
                "/deliver",
                json={
                    "request_id": "r1",
                    "response_text": "Hello!",
                    "tts_enabled": True,
                },
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["text"] == "Hello!"
        assert data["audio_b64"] is not None  # base64 encoded wav

    @patch("output_composer.main.synthesize", new_callable=AsyncMock)
    async def test_deliver_without_tts(self, mock_synth):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post(
                "/deliver",
                json={
                    "request_id": "r1",
                    "response_text": "Hello!",
                    "tts_enabled": False,
                },
            )
        assert resp.status_code == 200
        assert resp.json()["audio_b64"] is None
        mock_synth.assert_not_called()
