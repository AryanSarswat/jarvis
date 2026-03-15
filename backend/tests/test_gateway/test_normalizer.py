"""Tests for gateway.normalizer."""

from gateway.normalizer import from_audio_b64, from_text


class TestFromText:
    def test_creates_envelope(self):
        env = from_text("Hello JARVIS")
        assert env.payload.text == "Hello JARVIS"
        assert env.source.node_id == "repl"
        assert len(env.request_id) == 12

    def test_custom_source(self):
        env = from_text("hi", source_node_id="mobile1")
        assert env.source.node_id == "mobile1"


class TestFromAudioB64:
    def test_creates_envelope(self):
        env = from_audio_b64("dGVzdA==")
        assert env.payload.audio_b64 == "dGVzdA=="
        assert env.payload.text is None

    def test_custom_source(self):
        env = from_audio_b64("dGVzdA==", source_node_id="edge1")
        assert env.source.node_id == "edge1"
