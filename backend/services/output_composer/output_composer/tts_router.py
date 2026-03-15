"""TTS routing — select params from personality config, call perception /tts."""

from __future__ import annotations

import logging

import httpx
from jarvis_common.config import get_config, get_service_url

logger = logging.getLogger("output_composer.tts_router")


def get_tts_params(personality: str = "jarvis") -> dict:
    """Get TTS parameters from personality config."""
    config = get_config()
    tts_params = config.get("personality", {}).get("tts_params", {})
    return tts_params.get(personality, {"voice": "en_US-lessac-medium", "speed": 1.0, "pitch": 1.0})


async def synthesize(text: str, personality: str = "jarvis") -> bytes | None:
    """Call perception /tts and return WAV bytes, or None on failure."""
    params = get_tts_params(personality)
    url = f"{get_service_url('perception')}/tts"
    payload = {
        "text": text,
        "voice": params.get("voice", "en_US-lessac-medium"),
        "speed": params.get("speed", 1.0),
        "pitch": params.get("pitch", 1.0),
    }

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, json=payload)
            if resp.status_code == 200:
                return resp.content
            logger.warning(f"TTS returned {resp.status_code}: {resp.text[:200]}")
            return None
    except Exception as e:
        logger.warning(f"TTS call failed: {e}")
        return None


if __name__ == "__main__":
    import asyncio

    print("=== TTS Params ===")
    print(get_tts_params("jarvis"))

    async def demo():
        result = await synthesize("Hello, I am JARVIS.")
        if result:
            print(f"Synthesized {len(result)} bytes")
        else:
            print("TTS unavailable")

    asyncio.run(demo())
