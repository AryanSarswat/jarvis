"""Tests for output_composer.tts_router."""

from unittest.mock import patch

import respx
from httpx import Response
from output_composer.tts_router import get_tts_params, synthesize

_TTS_PARAMS = {"voice": "v", "speed": 1.0, "pitch": 1.0}


class TestGetTtsParams:
    def test_returns_config(self):
        test_config = {
            "personality": {
                "tts_params": {
                    "jarvis": {"voice": "test-voice", "speed": 1.5, "pitch": 0.8},
                },
            },
        }
        with patch("output_composer.tts_router.get_config", return_value=test_config):
            params = get_tts_params("jarvis")
        assert params["voice"] == "test-voice"
        assert params["speed"] == 1.5

    def test_returns_defaults(self):
        with patch("output_composer.tts_router.get_config", return_value={}):
            params = get_tts_params("unknown")
        assert params["voice"] == "en_US-lessac-medium"


class TestSynthesize:
    @respx.mock
    async def test_success(self):
        with (
            patch("output_composer.tts_router.get_service_url", return_value="http://perception:8002"),
            patch("output_composer.tts_router.get_tts_params", return_value=_TTS_PARAMS),
        ):
            respx.post("http://perception:8002/tts").mock(return_value=Response(200, content=b"wav data"))
            result = await synthesize("hello")
        assert result == b"wav data"

    @respx.mock
    async def test_http_error(self):
        with (
            patch("output_composer.tts_router.get_service_url", return_value="http://perception:8002"),
            patch("output_composer.tts_router.get_tts_params", return_value=_TTS_PARAMS),
        ):
            respx.post("http://perception:8002/tts").mock(return_value=Response(500, text="error"))
            result = await synthesize("hello")
        assert result is None

    async def test_connection_error(self):
        with (
            patch("output_composer.tts_router.get_service_url", return_value="http://localhost:99999"),
            patch("output_composer.tts_router.get_tts_params", return_value=_TTS_PARAMS),
        ):
            result = await synthesize("hello")
        assert result is None
