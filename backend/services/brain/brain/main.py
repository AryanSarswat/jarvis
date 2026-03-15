"""Brain service — planner + orchestrator in one service."""

import time
from datetime import datetime, timezone

from fastapi import FastAPI
from jarvis_common.models import BrainInput, BrainOutput

from brain.orchestrator import orchestrate
from brain.planner import plan

app = FastAPI(title="JARVIS Brain Service")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@app.post("/think", response_model=BrainOutput)
async def think(body: BrainInput):
    """Full pipeline: plan -> orchestrate -> compose response."""
    trace_steps: list[dict] = []

    # Step 1: Plan
    plan_started = _now_iso()
    plan_t0 = time.monotonic()
    task_plan, plan_trace = await plan(body.user_text, body.auth_level, body.user_id)
    plan_duration = (time.monotonic() - plan_t0) * 1000
    trace_steps.append(
        {
            "name": "brain.planner",
            "endpoint": "internal",
            "started_at": plan_started,
            "ended_at": _now_iso(),
            "duration_ms": round(plan_duration, 2),
            "status": "success",
            "request_summary": {"user_text": body.user_text[:100]},
            "response_summary": plan_trace,
        }
    )

    # Step 2: Orchestrate (includes composition)
    orch_started = _now_iso()
    orch_t0 = time.monotonic()
    response_text, orch_trace_steps = await orchestrate(task_plan, body)
    orch_duration = (time.monotonic() - orch_t0) * 1000
    trace_steps.append(
        {
            "name": "brain.orchestrator",
            "endpoint": "internal",
            "started_at": orch_started,
            "ended_at": _now_iso(),
            "duration_ms": round(orch_duration, 2),
            "status": "success",
            "request_summary": {"task_count": len(task_plan.tasks)},
            "response_summary": {"response_text_preview": response_text[:100]},
        }
    )
    trace_steps.extend(orch_trace_steps)

    return BrainOutput(
        request_id=body.request_id,
        response_text=response_text,
        trace_steps=trace_steps,
    )


@app.get("/health")
async def health():
    return {"status": "ok", "service": "brain"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8003)
