"""Build CommonRequestEnvelope from various input formats."""

from __future__ import annotations

from datetime import datetime, timezone

from jarvis_common.models import CommonRequestEnvelope, Payload, Source
from jarvis_common.utils import gen_request_id


def from_text(text: str, source_node_id: str = "repl") -> CommonRequestEnvelope:
    """Create envelope from text input."""
    return CommonRequestEnvelope(
        request_id=gen_request_id(),
        source=Source(node_id=source_node_id, type="repl"),
        timestamp=datetime.now(timezone.utc).isoformat(),
        payload=Payload(text=text),
    )


def from_audio_b64(audio_b64: str, source_node_id: str = "repl") -> CommonRequestEnvelope:
    """Create envelope from base64-encoded audio."""
    return CommonRequestEnvelope(
        request_id=gen_request_id(),
        source=Source(node_id=source_node_id, type="repl"),
        timestamp=datetime.now(timezone.utc).isoformat(),
        payload=Payload(audio_b64=audio_b64),
    )


if __name__ == "__main__":
    text_env = from_text("What's the weather today?")
    print("Text envelope:", text_env.model_dump_json(indent=2))

    audio_env = from_audio_b64("dGVzdA==", source_node_id="mobile1")
    print("Audio envelope:", audio_env.model_dump_json(indent=2))
