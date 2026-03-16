"""Brain service — RAG -> Plan -> Orchestrate -> Verify -> Render."""

import asyncio
import json
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from jarvis_common.models import BrainInput, BrainOutput, DAGNode, NodeResult
from jarvis_common.tracing import extract_langsmith_headers
from langsmith import traceable

from brain.orchestrator import execute_dag
from brain.planner import plan
from brain.rag import select_relevant
from brain.registry import init_registry
from brain.renderer import render_response
from brain.verifier import verify

MAX_VERIFY_RETRIES = 3


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_registry()
    yield


app = FastAPI(title="JARVIS Brain Service", lifespan=lifespan)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


async def _emit(queue: asyncio.Queue | None, step: str, message: str):
    """Push a status update to the queue if streaming is enabled."""
    if queue is not None:
        await queue.put(("status", {"step": step, "message": message}))


@app.post("/think", response_model=BrainOutput)
async def think(body: BrainInput, request: Request):
    """Full pipeline: RAG -> Plan -> Execute -> Verify -> Render."""
    ls_headers = extract_langsmith_headers(dict(request.headers))
    extra = {"parent": ls_headers} if ls_headers else {}
    return await _think_traced(body, langsmith_extra=extra)


@app.post("/think/stream")
async def think_stream(body: BrainInput):
    """SSE streaming pipeline — yields status updates at each step."""
    queue: asyncio.Queue = asyncio.Queue()

    async def run():
        result = await _run_pipeline(body, queue)
        await queue.put(("result", result))

    task = asyncio.create_task(run())

    async def generate():
        try:
            while True:
                event_type, data = await queue.get()
                if event_type == "result":
                    yield f"event: result\ndata: {json.dumps(data.model_dump())}\n\n"
                    break
                yield f"event: status\ndata: {json.dumps(data)}\n\n"
            await task
        except (asyncio.CancelledError, GeneratorExit):
            task.cancel()
            raise

    return StreamingResponse(generate(), media_type="text/event-stream")


@traceable(run_type="chain", name="brain.think")
async def _think_traced(body: BrainInput) -> BrainOutput:
    return await _run_pipeline(body, queue=None)


async def _run_pipeline(body: BrainInput, queue: asyncio.Queue | None = None) -> BrainOutput:
    """Unified pipeline. When queue is provided, pushes status updates for SSE streaming."""
    trace_steps: list[dict] = []

    # Step 1: RAG selection
    await _emit(queue, "rag", "Analyzing your request...")
    rag_started = _now_iso()
    rag_t0 = time.monotonic()
    rag = await select_relevant(body.user_text)
    rag_duration = (time.monotonic() - rag_t0) * 1000
    trace_steps.append(
        {
            "name": "brain.rag",
            "endpoint": "internal",
            "started_at": rag_started,
            "ended_at": _now_iso(),
            "duration_ms": round(rag_duration, 2),
            "status": "success",
            "request_summary": {"user_text": body.user_text[:100]},
            "response_summary": {"tools": rag.tools, "agents": rag.agents, "reasoning": rag.reasoning},
        }
    )

    # Step 2: Plan
    await _emit(queue, "planning", "Creating an execution plan...")
    plan_started = _now_iso()
    plan_t0 = time.monotonic()
    dag = await plan(body.user_text, rag, body.auth_level)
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
            "response_summary": {
                "intent": dag.user_intent_summary,
                "node_count": len(dag.nodes),
                "has_raw_response": dag.raw_response is not None,
            },
        }
    )

    # Chitchat bypass
    if dag.raw_response and not dag.nodes:
        return BrainOutput(request_id=body.request_id, response_text=dag.raw_response, trace_steps=trace_steps)

    # Step 3: Execute + Verify loop
    results: dict[str, NodeResult] = {}

    # Build orchestrator callbacks only when streaming
    on_start = None
    on_complete = None
    if queue is not None:

        async def on_start(node: DAGNode):
            await queue.put(("status", {"step": "executing", "message": f"Working on: {node.intent}..."}))

        async def on_complete(node: DAGNode, result: NodeResult):
            if result.status == "success":
                msg = f"Completed: {node.skill}"
            else:
                msg = f"Issue with {node.skill}, continuing..."
            await queue.put(("status", {"step": "executing", "message": msg}))

    for attempt in range(MAX_VERIFY_RETRIES):
        orch_started = _now_iso()
        orch_t0 = time.monotonic()
        results = await execute_dag(dag, on_node_start=on_start, on_node_complete=on_complete)
        orch_duration = (time.monotonic() - orch_t0) * 1000
        trace_steps.append(
            {
                "name": f"brain.orchestrator.attempt_{attempt + 1}",
                "endpoint": "internal",
                "started_at": orch_started,
                "ended_at": _now_iso(),
                "duration_ms": round(orch_duration, 2),
                "status": "success",
                "request_summary": {"node_count": len(dag.nodes)},
                "response_summary": {
                    "results": {nid: {"status": r.status, "skill": r.skill} for nid, r in results.items()}
                },
            }
        )

        # Verify
        await _emit(queue, "verifying", "Checking results...")
        verify_started = _now_iso()
        verify_t0 = time.monotonic()
        verification = await verify(body.user_text, dag, results)
        verify_duration = (time.monotonic() - verify_t0) * 1000
        trace_steps.append(
            {
                "name": f"brain.verifier.attempt_{attempt + 1}",
                "endpoint": "internal",
                "started_at": verify_started,
                "ended_at": _now_iso(),
                "duration_ms": round(verify_duration, 2),
                "status": "success",
                "request_summary": {"attempt": attempt + 1},
                "response_summary": {"satisfied": verification.satisfied, "reasoning": verification.reasoning},
            }
        )

        if verification.satisfied:
            break
        if verification.needs_clarification:
            return BrainOutput(
                request_id=body.request_id,
                response_text=verification.clarification_question or "Could you clarify your request?",
                trace_steps=trace_steps,
            )
        if verification.new_plan:
            await _emit(queue, "planning", "Refining the plan and retrying...")
            dag = verification.new_plan

    # Step 4: Render
    await _emit(queue, "rendering", "Composing final response...")
    render_started = _now_iso()
    render_t0 = time.monotonic()
    response_text = await render_response(body.user_text, results)
    render_duration = (time.monotonic() - render_t0) * 1000
    trace_steps.append(
        {
            "name": "brain.renderer",
            "endpoint": "internal",
            "started_at": render_started,
            "ended_at": _now_iso(),
            "duration_ms": round(render_duration, 2),
            "status": "success",
            "request_summary": {"completed_nodes": list(results.keys())},
            "response_summary": {"response_text_preview": response_text[:100]},
        }
    )

    return BrainOutput(request_id=body.request_id, response_text=response_text, trace_steps=trace_steps)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "brain"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8003)
