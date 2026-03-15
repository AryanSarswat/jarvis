"""Tests for perception.main."""

from unittest.mock import patch

from httpx import ASGITransport, AsyncClient

# Patch models before importing app to avoid loading real whisper/piper
with patch("perception.stt.load_model"), patch("perception.tts.load_model"):
    from perception.main import app


class TestHealth:
    async def test_health(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["service"] == "perception"
        assert "stt_ready" in data
        assert "tts_ready" in data


class TestSTTEndpoint:
    @patch("perception.stt.transcribe")
    async def test_stt_json(self, mock_transcribe):
        mock_transcribe.return_value = {"text": "hello", "confidence": 0.95, "language": "en"}
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post("/stt", json={"audio_b64": "dGVzdA=="})
        assert resp.status_code == 200
        assert resp.json()["text"] == "hello"


class TestTTSEndpoint:
    @patch("perception.tts.synthesize")
    async def test_tts_success(self, mock_synth):
        mock_synth.return_value = b"RIFF wav data"
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post("/tts", json={"text": "hello"})
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "audio/wav"

    @patch("perception.tts.synthesize", side_effect=RuntimeError("not available"))
    async def test_tts_unavailable(self, mock_synth):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.post("/tts", json={"text": "hello"})
        assert resp.status_code == 503
