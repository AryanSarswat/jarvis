"""Text-to-speech via Piper."""

from __future__ import annotations

import logging
import subprocess
import tempfile

logger = logging.getLogger("perception.tts")

_piper_ready = False


def load_model():
    """Verify piper-tts is available."""
    global _piper_ready
    try:
        subprocess.run(["piper", "--help"], capture_output=True, timeout=10)
        _piper_ready = True
        logger.info("Piper TTS ready")
    except (FileNotFoundError, subprocess.TimeoutExpired):
        logger.warning("Piper TTS not found, TTS will be unavailable")
        _piper_ready = False


def synthesize(text: str, voice: str = "en_US-lessac-medium", speed: float = 1.0, pitch: float = 1.0) -> bytes:
    """Synthesize text to WAV bytes using Piper."""
    if not _piper_ready:
        raise RuntimeError("Piper TTS not available")

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as out_f:
        cmd = [
            "piper",
            "--model",
            voice,
            "--output_file",
            out_f.name,
            "--length-scale",
            str(1.0 / speed),
        ]
        proc = subprocess.run(
            cmd,
            input=text.encode(),
            capture_output=True,
            timeout=30,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Piper failed: {proc.stderr.decode()}")

        return out_f.read()


if __name__ == "__main__":
    load_model()
    if _piper_ready:
        wav = synthesize("Hello, I am JARVIS.")
        print(f"Synthesized {len(wav)} bytes of audio")
    else:
        print("Piper TTS not available")
