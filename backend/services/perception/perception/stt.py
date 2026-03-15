"""Speech-to-text via whisper.cpp."""

from __future__ import annotations

import logging
import os
import tempfile

from pywhispercpp.model import Model

logger = logging.getLogger("perception.stt")

_model: Model | None = None


def load_model():
    """Load whisper.cpp model on startup."""
    global _model
    model_name = os.getenv("WHISPER_MODEL", "base.en")
    logger.info(f"Loading whisper model: {model_name}")
    _model = Model(model_name)
    logger.info("Whisper model loaded")


def transcribe(audio_bytes: bytes) -> dict:
    """Transcribe audio bytes to text. Returns {text, confidence, language}."""
    if _model is None:
        raise RuntimeError("Whisper model not loaded")

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as f:
        f.write(audio_bytes)
        f.flush()
        segments = _model.transcribe(f.name)

    text = " ".join(seg.text.strip() for seg in segments).strip()
    return {
        "text": text,
        "confidence": 0.95,
        "language": "en",
    }


if __name__ == "__main__":
    load_model()
    # Demo: transcribe would need real WAV bytes
    print(f"Model loaded: {_model is not None}")
