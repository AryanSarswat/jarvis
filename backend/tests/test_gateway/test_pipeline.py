"""Tests for gateway.pipeline."""

from unittest.mock import AsyncMock, patch

from gateway.pipeline import _noop_stt_traced, run_pipeline
from jarvis_common.models import (
    AuthResult,
    BrainOutput,
    CommonRequestEnvelope,
    DeliverOutput,
    Payload,
    TraceStep,
)


class TestNoopSttTraced:
    async def test_returns_none_and_skipped(self):
        text, trace = await _noop_stt_traced()
        assert text is None
        assert trace.status == "skipped"
        assert trace.name == "stt"
        assert trace.duration_ms == 0.0


class TestRunPipeline:
    async def test_no_text_or_audio(self):
        env = CommonRequestEnvelope(
            request_id="test1",
            payload=Payload(),
        )
        auth_result = AuthResult(authenticated=True, auth_level="owner", user_id="aryan", session_token="tok")
        auth_trace = TraceStep(
            name="auth",
            service="auth",
            endpoint="/verify",
            started_at="t0",
            ended_at="t1",
            duration_ms=10,
            status="success",
        )
        with patch("gateway.pipeline._call_auth_traced", new_callable=AsyncMock) as mock_auth:
            mock_auth.return_value = (auth_result, auth_trace)
            resp = await run_pipeline(env)
        assert resp.error == "No text or audio provided"
        assert resp.trace is not None

    async def test_success_path(self):
        env = CommonRequestEnvelope(
            request_id="test2",
            payload=Payload(text="Hello"),
        )

        auth_trace = TraceStep(
            name="auth",
            service="auth",
            endpoint="/verify",
            started_at="t0",
            ended_at="t1",
            duration_ms=10,
            status="success",
        )
        stt_trace = TraceStep(
            name="stt",
            service="perception",
            endpoint="",
            started_at="t0",
            ended_at="t0",
            duration_ms=0,
            status="skipped",
        )
        brain_trace = TraceStep(
            name="brain",
            service="brain",
            endpoint="/think",
            started_at="t0",
            ended_at="t1",
            duration_ms=50,
            status="success",
        )
        output_trace = TraceStep(
            name="output",
            service="output_composer",
            endpoint="/deliver",
            started_at="t0",
            ended_at="t1",
            duration_ms=20,
            status="success",
        )

        with (
            patch("gateway.pipeline._call_auth_traced", new_callable=AsyncMock) as mock_auth,
            patch("gateway.pipeline._noop_stt_traced", new_callable=AsyncMock) as mock_stt,
            patch("gateway.pipeline._call_brain_traced", new_callable=AsyncMock) as mock_brain,
            patch("gateway.pipeline._call_output_traced", new_callable=AsyncMock) as mock_output,
        ):
            mock_auth.return_value = (
                AuthResult(authenticated=True, auth_level="owner", user_id="aryan", session_token="tok"),
                auth_trace,
            )
            mock_stt.return_value = (None, stt_trace)
            mock_brain.return_value = (
                BrainOutput(request_id="test2", response_text="Hi there!"),
                brain_trace,
            )
            mock_output.return_value = (
                DeliverOutput(request_id="test2", text="Hi there!"),
                output_trace,
            )
            resp = await run_pipeline(env)

        assert resp.text == "Hi there!"
        assert resp.error is None
        assert resp.trace is not None
        assert len(resp.trace.steps) == 4

    async def test_exception_returns_error(self):
        env = CommonRequestEnvelope(request_id="test3", payload=Payload(text="crash"))
        with patch("gateway.pipeline._call_auth_traced", side_effect=Exception("boom")):
            resp = await run_pipeline(env)
        assert resp.error == "boom"
        assert "error" in resp.text.lower()
