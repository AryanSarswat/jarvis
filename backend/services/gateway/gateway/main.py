"""Gateway service — main entry point and routes."""

from __future__ import annotations

import base64

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from jarvis_common.models import CommonRequestEnvelope, PipelineResponse
from pydantic import BaseModel

from gateway.normalizer import from_audio_b64, from_text
from gateway.pipeline import run_pipeline, run_pipeline_stream

app = FastAPI(title="JARVIS Gateway")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TextInput(BaseModel):
    text: str
    source_node_id: str = "repl"
    verbosity: bool = False


@app.post("/process/text", response_model=PipelineResponse)
async def process_text(body: TextInput):
    """Process text input through the full pipeline."""
    envelope = from_text(body.text, body.source_node_id)
    if body.verbosity:
        return StreamingResponse(run_pipeline_stream(envelope), media_type="text/event-stream")
    return await run_pipeline(envelope)


@app.post("/process/audio", response_model=PipelineResponse)
async def process_audio(
    file: UploadFile = File(...),
    source_node_id: str = Form("repl"),
    verbosity: bool = Form(False),
):
    """Process audio input through the full pipeline."""
    audio_bytes = await file.read()
    audio_b64 = base64.b64encode(audio_bytes).decode()
    envelope = from_audio_b64(audio_b64, source_node_id)
    if verbosity:
        return StreamingResponse(run_pipeline_stream(envelope), media_type="text/event-stream")
    return await run_pipeline(envelope)


@app.post("/process", response_model=PipelineResponse)
async def process_full(envelope: CommonRequestEnvelope):
    """Process a full CommonRequestEnvelope."""
    return await run_pipeline(envelope)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "gateway"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
