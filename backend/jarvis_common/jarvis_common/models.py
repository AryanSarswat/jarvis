"""All JARVIS data contracts."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field


class Source(BaseModel):
    node_id: str = "repl"
    type: str = "repl"  # repl | edge_node | mobile


class Payload(BaseModel):
    text: Optional[str] = None
    audio_b64: Optional[str] = None
    image_b64: Optional[str] = None
    sensor_data: Optional[dict] = None


class CommonRequestEnvelope(BaseModel):
    request_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:12])
    source: Source = Field(default_factory=Source)
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    payload: Payload = Field(default_factory=Payload)
    session_token: Optional[str] = None


class AuthResult(BaseModel):
    authenticated: bool
    auth_level: str  # owner | trusted | guest | unknown
    user_id: Optional[str] = None
    session_token: str


# Perception
class STTRequest(BaseModel):
    audio_b64: str


class STTResponse(BaseModel):
    text: str
    confidence: float = 1.0
    language: str = "en"


class TTSRequest(BaseModel):
    text: str
    voice: str = "en_US-lessac-medium"
    speed: float = 1.0
    pitch: float = 1.0


class PerceptionResult(BaseModel):
    transcribed_text: Optional[str] = None
    image_description: Optional[str] = None
    location_context: Optional[str] = None


# Brain
class BrainInput(BaseModel):
    request_id: str
    user_text: str
    auth_level: str
    user_id: Optional[str] = None
    source: Source = Field(default_factory=Source)


class TaskItem(BaseModel):
    id: str
    skill: str
    action: str
    depends_on: list[str] = Field(default_factory=list)
    priority: int = 1


class ConditionalTask(BaseModel):
    condition: str
    task: TaskItem


class TaskPlan(BaseModel):
    user_intent_summary: str
    tasks: list[TaskItem] = Field(default_factory=list)
    conditional_tasks: list[ConditionalTask] = Field(default_factory=list)
    requires_user_response: bool = False
    raw_response: Optional[str] = None


class AgentTask(BaseModel):
    task_id: str
    skill: str
    action: str
    context: dict = Field(default_factory=dict)


class AgentResult(BaseModel):
    task_id: str
    skill: str
    status: str  # success | error | not_implemented
    data: dict = Field(default_factory=dict)
    error: Optional[str] = None


class BrainOutput(BaseModel):
    request_id: str
    response_text: str
    actions: list[dict] = Field(default_factory=list)
    trace_steps: list[dict] = Field(default_factory=list)  # trace from brain internals


# Output
class DeliverInput(BaseModel):
    request_id: str
    response_text: str
    source: Source = Field(default_factory=Source)
    tts_enabled: bool = True


class DeliverOutput(BaseModel):
    request_id: str
    text: str
    audio_b64: Optional[str] = None


class PipelineResponse(BaseModel):
    request_id: str
    text: str
    audio_b64: Optional[str] = None
    error: Optional[str] = None
    trace: Optional["PipelineTrace"] = None


# Tracing
class TraceStep(BaseModel):
    name: str  # e.g. "auth", "stt", "brain.planner", "brain.orchestrator.iteration_1", "brain.agent.weather"
    service: str
    endpoint: str
    started_at: str
    ended_at: str
    duration_ms: float
    status: str  # "success" | "error" | "skipped"
    request_summary: dict = Field(default_factory=dict)
    response_summary: dict = Field(default_factory=dict)
    children: list["TraceStep"] = Field(default_factory=list)
    error: Optional[str] = None


class PipelineTrace(BaseModel):
    request_id: str
    started_at: str
    ended_at: str
    total_duration_ms: float
    steps: list[TraceStep]


# Rebuild forward references
PipelineResponse.model_rebuild()
TraceStep.model_rebuild()


if __name__ == "__main__":
    # Demo: create instances of each model and print them
    src = Source(node_id="edge1", type="edge_node")
    print("Source:", src)

    payload = Payload(text="Hello JARVIS")
    env = CommonRequestEnvelope(payload=payload)
    print("Envelope:", env.model_dump_json(indent=2))

    auth = AuthResult(authenticated=True, auth_level="owner", user_id="aryan", session_token="demo-token")
    print("AuthResult:", auth)

    task = TaskItem(id="t1", skill="weather", action="Get current weather in NYC")
    plan = TaskPlan(user_intent_summary="Check weather", tasks=[task])
    print("TaskPlan:", plan.model_dump_json(indent=2))

    trace = TraceStep(
        name="demo",
        service="test",
        endpoint="/demo",
        started_at="2024-01-01T00:00:00Z",
        ended_at="2024-01-01T00:00:01Z",
        duration_ms=1000,
        status="success",
    )
    print("TraceStep:", trace)
