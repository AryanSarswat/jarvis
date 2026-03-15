"""Output Composer service — delivery layer (TTS only)."""

from __future__ import annotations

import base64

from fastapi import FastAPI
from jarvis_common.models import DeliverInput, DeliverOutput

from output_composer.tts_router import synthesize

app = FastAPI(title="JARVIS Output Composer")


@app.post("/deliver", response_model=DeliverOutput)
async def deliver(body: DeliverInput):
    """Deliver response: text pass-through + optional TTS audio."""
    audio_b64 = None
    if body.tts_enabled and body.response_text:
        wav_bytes = await synthesize(body.response_text)
        if wav_bytes:
            audio_b64 = base64.b64encode(wav_bytes).decode()

    return DeliverOutput(
        request_id=body.request_id,
        text=body.response_text,
        audio_b64=audio_b64,
    )


@app.get("/health")
async def health():
    return {"status": "ok", "service": "output_composer"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8005)
