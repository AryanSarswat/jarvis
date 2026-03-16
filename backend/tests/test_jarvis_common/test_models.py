"""Tests for jarvis_common.models."""

from jarvis_common.models import (
    AgentResult,
    AgentTask,
    AuthResult,
    BrainInput,
    BrainOutput,
    CommonRequestEnvelope,
    DAGNode,
    DeliverInput,
    DeliverOutput,
    ExecutionDAG,
    NodeResult,
    Payload,
    PerceptionResult,
    PipelineResponse,
    PipelineTrace,
    RAGSelection,
    Source,
    STTRequest,
    STTResponse,
    TraceStep,
    TTSRequest,
    VerificationResult,
)


class TestSource:
    def test_defaults(self):
        s = Source()
        assert s.node_id == "repl"
        assert s.type == "repl"

    def test_custom(self):
        s = Source(node_id="edge1", type="edge_node")
        assert s.node_id == "edge1"


class TestPayload:
    def test_defaults(self):
        p = Payload()
        assert p.text is None
        assert p.audio_b64 is None

    def test_with_text(self):
        p = Payload(text="hello")
        assert p.text == "hello"


class TestCommonRequestEnvelope:
    def test_auto_generates_request_id(self):
        e = CommonRequestEnvelope()
        assert len(e.request_id) == 12
        assert e.request_id.isalnum()

    def test_auto_generates_timestamp(self):
        e = CommonRequestEnvelope()
        assert e.timestamp  # non-empty
        assert "T" in e.timestamp  # ISO format

    def test_unique_request_ids(self):
        e1 = CommonRequestEnvelope()
        e2 = CommonRequestEnvelope()
        assert e1.request_id != e2.request_id

    def test_with_payload(self):
        e = CommonRequestEnvelope(payload=Payload(text="test"))
        assert e.payload.text == "test"

    def test_serialization_roundtrip(self):
        e = CommonRequestEnvelope(payload=Payload(text="roundtrip"))
        data = e.model_dump()
        e2 = CommonRequestEnvelope(**data)
        assert e2.payload.text == "roundtrip"
        assert e2.request_id == e.request_id


class TestAuthResult:
    def test_construction(self):
        a = AuthResult(authenticated=True, auth_level="owner", user_id="aryan", session_token="tok")
        assert a.authenticated is True
        assert a.auth_level == "owner"
        assert a.user_id == "aryan"


class TestSTTModels:
    def test_stt_request(self):
        r = STTRequest(audio_b64="base64data")
        assert r.audio_b64 == "base64data"

    def test_stt_response_defaults(self):
        r = STTResponse(text="hello")
        assert r.confidence == 1.0
        assert r.language == "en"


class TestTTSRequest:
    def test_defaults(self):
        r = TTSRequest(text="hello")
        assert r.voice == "en_US-lessac-medium"
        assert r.speed == 1.0


class TestPerceptionResult:
    def test_defaults(self):
        p = PerceptionResult()
        assert p.transcribed_text is None


class TestBrainModels:
    def test_brain_input(self):
        b = BrainInput(request_id="r1", user_text="hi", auth_level="owner")
        assert b.user_id is None


class TestDAGModels:
    def test_rag_selection_defaults(self):
        r = RAGSelection()
        assert r.tools == []
        assert r.agents == []

    def test_dag_node(self):
        n = DAGNode(id="n1", type="tool_call", skill="weather", intent="get weather")
        assert n.depends_on == []
        assert n.tools == []

    def test_execution_dag_empty(self):
        d = ExecutionDAG(user_intent_summary="test")
        assert d.nodes == []
        assert d.raw_response is None

    def test_execution_dag_with_nodes(self):
        d = ExecutionDAG(
            user_intent_summary="test",
            nodes=[DAGNode(id="n1", type="tool_call", skill="s", intent="i")],
        )
        assert len(d.nodes) == 1

    def test_node_result(self):
        nr = NodeResult(node_id="n1", skill="weather", status="success")
        assert nr.data == {}
        assert nr.error is None

    def test_verification_result(self):
        vr = VerificationResult(satisfied=True, reasoning="all good")
        assert vr.new_plan is None
        assert vr.needs_clarification is False


class TestAgentModels:
    def test_agent_task(self):
        at = AgentTask(task_id="t1", skill="weather", action="get weather")
        assert at.context == {}

    def test_agent_result(self):
        ar = AgentResult(task_id="t1", skill="weather", status="success")
        assert ar.data == {}
        assert ar.error is None

    def test_agent_result_error(self):
        ar = AgentResult(task_id="t1", skill="weather", status="error", error="fail")
        assert ar.error == "fail"


class TestBrainOutput:
    def test_defaults(self):
        bo = BrainOutput(request_id="r1", response_text="hello")
        assert bo.actions == []
        assert bo.trace_steps == []


class TestDeliverModels:
    def test_deliver_input(self):
        di = DeliverInput(request_id="r1", response_text="hello")
        assert di.tts_enabled is True

    def test_deliver_output(self):
        do = DeliverOutput(request_id="r1", text="hello")
        assert do.audio_b64 is None


class TestPipelineResponse:
    def test_without_trace(self):
        pr = PipelineResponse(request_id="r1", text="hello")
        assert pr.trace is None
        assert pr.error is None

    def test_with_trace(self):
        trace = PipelineTrace(
            request_id="r1",
            started_at="2024-01-01T00:00:00",
            ended_at="2024-01-01T00:00:01",
            total_duration_ms=1000,
            steps=[],
        )
        pr = PipelineResponse(request_id="r1", text="hello", trace=trace)
        assert pr.trace.total_duration_ms == 1000


class TestTraceStep:
    def test_basic(self):
        ts = TraceStep(
            name="auth",
            service="auth",
            endpoint="/verify",
            started_at="2024-01-01T00:00:00",
            ended_at="2024-01-01T00:00:01",
            duration_ms=100,
            status="success",
        )
        assert ts.children == []
        assert ts.error is None

    def test_nested_children(self):
        child = TraceStep(
            name="brain.planner",
            service="brain",
            endpoint="internal",
            started_at="t0",
            ended_at="t1",
            duration_ms=50,
            status="success",
        )
        parent = TraceStep(
            name="brain",
            service="brain",
            endpoint="/think",
            started_at="t0",
            ended_at="t1",
            duration_ms=100,
            status="success",
            children=[child],
        )
        assert len(parent.children) == 1
        assert parent.children[0].name == "brain.planner"

    def test_serialization_roundtrip(self):
        ts = TraceStep(
            name="test",
            service="test",
            endpoint="/test",
            started_at="t0",
            ended_at="t1",
            duration_ms=10,
            status="success",
            request_summary={"key": "val"},
        )
        data = ts.model_dump()
        ts2 = TraceStep(**data)
        assert ts2.request_summary == {"key": "val"}
