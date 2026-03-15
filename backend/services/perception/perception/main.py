"""Perception service — STT and TTS endpoints."""

from __future__ import annotations

import base64
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import Response
from jarvis_common.models import STTResponse, TTSRequest

from perception import stt, tts


@asynccontextmanager
async def lifespan(app: FastAPI):
    stt.load_model()
    tts.load_model()
    yield


app = FastAPI(title="JARVIS Perception Service", lifespan=lifespan)


@app.post("/stt", response_model=STTResponse)
async def stt_endpoint(request: Request, file: UploadFile | None = File(None)):
    """Transcribe audio to text. Accepts multipart file or JSON with audio_b64."""
    if file is not None and file.filename:
        audio_bytes = await file.read()
    else:
        # Try JSON body
        try:
            body = await request.json()
            audio_b64 = body.get("audio_b64", "")
            if not audio_b64:
                raise HTTPException(400, "Provide audio file or audio_b64")
            audio_bytes = base64.b64decode(audio_b64)
        except Exception:
            raise HTTPException(400, "Provide audio file or JSON with audio_b64")

    result = stt.transcribe(audio_bytes)
    return STTResponse(**result)


@app.post("/tts")
async def tts_endpoint(req: TTSRequest):
    """Synthesize text to speech. Returns WAV audio bytes."""
    try:
        wav_bytes = tts.synthesize(
            text=req.text,
            voice=req.voice,
            speed=req.speed,
            pitch=req.pitch,
        )
        return Response(content=wav_bytes, media_type="audio/wav")
    except RuntimeError as e:
        raise HTTPException(503, str(e))


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "perception",
        "stt_ready": stt._model is not None,
        "tts_ready": tts._piper_ready,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8002)
