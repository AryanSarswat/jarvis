"""Pipeline orchestration — chains service calls."""

from __future__ import annotations

import asyncio
import logging
import time
from datetime import datetime, timezone

import httpx
from jarvis_common.config import get_service_url
from jarvis_common.models import (
    AuthResult,
    BrainInput,
    BrainOutput,
    CommonRequestEnvelope,
    DeliverInput,
    DeliverOutput,
    PipelineResponse,
    PipelineTrace,
    STTResponse,
    TraceStep,
)

logger = logging.getLogger("gateway.pipeline")

HTTP_TIMEOUT = 60.0


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


async def run_pipeline(envelope: CommonRequestEnvelope) -> PipelineResponse:
    """Execute the full JARVIS pipeline: auth+perception -> brain -> output."""
    request_id = envelope.request_id
    logger.info(f"[{request_id}] Pipeline started")

    pipeline_started_at = _now_iso()
    pipeline_t0 = time.monotonic()
    trace_steps: list[TraceStep] = []

    async with httpx.AsyncClient(timeout=HTTP_TIMEOUT) as client:
        try:
            # Step 1: Auth + Perception (STT) in parallel
            auth_coro = _call_auth_traced(client, envelope)
            stt_coro = _call_stt_traced(client, envelope) if envelope.payload.audio_b64 else _noop_stt_traced()
            (auth_result, auth_trace), (stt_text, stt_trace) = await asyncio.gather(auth_coro, stt_coro)

            trace_steps.append(auth_trace)
            trace_steps.append(stt_trace)

            # Determine final text
            user_text = stt_text or envelope.payload.text or ""
            if not user_text:
                pipeline_ended_at = _now_iso()
                pipeline_duration = (time.monotonic() - pipeline_t0) * 1000
                trace = PipelineTrace(
                    request_id=request_id,
                    started_at=pipeline_started_at,
                    ended_at=pipeline_ended_at,
                    total_duration_ms=round(pipeline_duration, 2),
                    steps=trace_steps,
                )
                return PipelineResponse(
                    request_id=request_id,
                    text="I didn't receive any input to process.",
                    error="No text or audio provided",
                    trace=trace,
                )

            logger.info(f"[{request_id}] User text: {user_text!r}")

            # Step 2: Brain
            brain_input = BrainInput(
                request_id=request_id,
                user_text=user_text,
                auth_level=auth_result.auth_level,
                user_id=auth_result.user_id,
                source=envelope.source,
            )
            brain_output, brain_trace = await _call_brain_traced(client, brain_input)
            trace_steps.append(brain_trace)
            logger.info(f"[{request_id}] Brain response: {brain_output.response_text[:100]!r}")

            # Step 3: Output Composer
            deliver_input = DeliverInput(
                request_id=request_id,
                response_text=brain_output.response_text,
                source=envelope.source,
                tts_enabled=True,
            )
            deliver_output, output_trace = await _call_output_traced(client, deliver_input)
            trace_steps.append(output_trace)

            pipeline_ended_at = _now_iso()
            pipeline_duration = (time.monotonic() - pipeline_t0) * 1000
            trace = PipelineTrace(
                request_id=request_id,
                started_at=pipeline_started_at,
                ended_at=pipeline_ended_at,
                total_duration_ms=round(pipeline_duration, 2),
                steps=trace_steps,
            )

            return PipelineResponse(
                request_id=request_id,
                text=deliver_output.text,
                audio_b64=deliver_output.audio_b64,
                trace=trace,
            )

        except Exception as e:
            logger.error(f"[{request_id}] Pipeline error: {e}")
            pipeline_ended_at = _now_iso()
            pipeline_duration = (time.monotonic() - pipeline_t0) * 1000
            trace = PipelineTrace(
                request_id=request_id,
                started_at=pipeline_started_at,
                ended_at=pipeline_ended_at,
                total_duration_ms=round(pipeline_duration, 2),
                steps=trace_steps,
            )
            return PipelineResponse(
                request_id=request_id,
                text="I encountered an error processing your request.",
                error=str(e),
                trace=trace,
            )


async def _call_auth_traced(client: httpx.AsyncClient, envelope: CommonRequestEnvelope) -> tuple[AuthResult, TraceStep]:
    url = f"{get_service_url('auth')}/verify"
    started_at = _now_iso()
    t0 = time.monotonic()
    status = "success"
    error = None
    response_summary: dict = {}
    try:
        resp = await client.post(url, json=envelope.model_dump())
        resp.raise_for_status()
        result = AuthResult(**resp.json())
        response_summary = {"auth_level": result.auth_level, "authenticated": result.authenticated}
        return result, TraceStep(
            name="auth",
            service="auth",
            endpoint=url,
            started_at=started_at,
            ended_at=_now_iso(),
            duration_ms=round((time.monotonic() - t0) * 1000, 2),
            status=status,
            request_summary={"source": envelope.source.node_id},
            response_summary=response_summary,
        )
    except Exception as e:
        error = str(e)
        raise
    finally:
        if error:
            # Won't reach here if we re-raise, but kept for completeness
            pass


async def _call_stt_traced(client: httpx.AsyncClient, envelope: CommonRequestEnvelope) -> tuple[str | None, TraceStep]:
    url = f"{get_service_url('perception')}/stt"
    started_at = _now_iso()
    t0 = time.monotonic()
    error = None
    try:
        resp = await client.post(url, json={"audio_b64": envelope.payload.audio_b64})
        resp.raise_for_status()
        data = STTResponse(**resp.json())
        text = data.text if data.text else None
        trace = TraceStep(
            name="stt",
            service="perception",
            endpoint=url,
            started_at=started_at,
            ended_at=_now_iso(),
            duration_ms=round((time.monotonic() - t0) * 1000, 2),
            status="success",
            request_summary={"audio_length": len(envelope.payload.audio_b64 or "")},
            response_summary={"text": text, "confidence": data.confidence},
        )
        return text, trace
    except Exception as e:
        error = str(e)
        trace = TraceStep(
            name="stt",
            service="perception",
            endpoint=url,
            started_at=started_at,
            ended_at=_now_iso(),
            duration_ms=round((time.monotonic() - t0) * 1000, 2),
            status="error",
            error=error,
        )
        raise


async def _noop_stt_traced() -> tuple[str | None, TraceStep]:
    now = _now_iso()
    trace = TraceStep(
        name="stt",
        service="perception",
        endpoint="",
        started_at=now,
        ended_at=now,
        duration_ms=0.0,
        status="skipped",
        response_summary={"reason": "no audio provided"},
    )
    return None, trace


async def _call_brain_traced(client: httpx.AsyncClient, brain_input: BrainInput) -> tuple[BrainOutput, TraceStep]:
    url = f"{get_service_url('brain')}/think"
    started_at = _now_iso()
    t0 = time.monotonic()
    try:
        resp = await client.post(url, json=brain_input.model_dump())
        resp.raise_for_status()
        result = BrainOutput(**resp.json())

        # Convert brain's internal trace_steps into TraceStep children
        children = []
        for step_dict in result.trace_steps:
            children.append(
                TraceStep(
                    name=step_dict.get("name", "brain.unknown"),
                    service="brain",
                    endpoint=step_dict.get("endpoint", "internal"),
                    started_at=step_dict.get("started_at", ""),
                    ended_at=step_dict.get("ended_at", ""),
                    duration_ms=step_dict.get("duration_ms", 0),
                    status=step_dict.get("status", "success"),
                    request_summary=step_dict.get("request_summary", {}),
                    response_summary=step_dict.get("response_summary", {}),
                    error=step_dict.get("error"),
                )
            )

        trace = TraceStep(
            name="brain",
            service="brain",
            endpoint=url,
            started_at=started_at,
            ended_at=_now_iso(),
            duration_ms=round((time.monotonic() - t0) * 1000, 2),
            status="success",
            request_summary={"user_text": brain_input.user_text[:100]},
            response_summary={"response_text": result.response_text[:100]},
            children=children,
        )
        return result, trace
    except Exception as e:
        trace = TraceStep(
            name="brain",
            service="brain",
            endpoint=url,
            started_at=started_at,
            ended_at=_now_iso(),
            duration_ms=round((time.monotonic() - t0) * 1000, 2),
            status="error",
            request_summary={"user_text": brain_input.user_text[:100]},
            error=str(e),
        )
        raise


async def _call_output_traced(
    client: httpx.AsyncClient, deliver_input: DeliverInput
) -> tuple[DeliverOutput, TraceStep]:
    url = f"{get_service_url('output_composer')}/deliver"
    started_at = _now_iso()
    t0 = time.monotonic()
    try:
        resp = await client.post(url, json=deliver_input.model_dump())
        resp.raise_for_status()
        result = DeliverOutput(**resp.json())
        trace = TraceStep(
            name="output",
            service="output_composer",
            endpoint=url,
            started_at=started_at,
            ended_at=_now_iso(),
            duration_ms=round((time.monotonic() - t0) * 1000, 2),
            status="success",
            request_summary={
                "response_text": deliver_input.response_text[:100],
                "tts_enabled": deliver_input.tts_enabled,
            },
            response_summary={"has_audio": result.audio_b64 is not None},
        )
        return result, trace
    except Exception as e:
        trace = TraceStep(
            name="output",
            service="output_composer",
            endpoint=url,
            started_at=started_at,
            ended_at=_now_iso(),
            duration_ms=round((time.monotonic() - t0) * 1000, 2),
            status="error",
            error=str(e),
        )
        raise


if __name__ == "__main__":
    from gateway.normalizer import from_text

    async def demo():
        env = from_text("Hello JARVIS, how are you?")
        print(f"Running pipeline with: {env.payload.text}")
        result = await run_pipeline(env)
        print(f"Response: {result.text}")
        if result.error:
            print(f"Error: {result.error}")

    asyncio.run(demo())
