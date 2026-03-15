"""ReAct loop: dispatch tasks, evaluate, compose final response."""

from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone

from jarvis_common.llm_client import chat, chat_json
from jarvis_common.models import AgentResult, BrainInput, TaskPlan

from brain.agent_executor import execute_tasks
from brain.prompts import COMPOSE_PROMPT, ORCHESTRATOR_EVAL_PROMPT

logger = logging.getLogger("brain.orchestrator")

MAX_ITERATIONS = 5


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


async def orchestrate(task_plan: TaskPlan, brain_input: BrainInput) -> tuple[str, list[dict]]:
    """Run the orchestration loop and return (response_text, trace_steps)."""
    trace_steps: list[dict] = []

    # Simple chat bypass — no tasks needed
    if task_plan.raw_response and not task_plan.tasks:
        return task_plan.raw_response, trace_steps

    completed: dict[str, AgentResult] = {}
    pending = {t.id: t for t in task_plan.tasks}

    for iteration in range(MAX_ITERATIONS):
        iter_started = _now_iso()
        iter_t0 = time.monotonic()
        logger.info(f"Orchestrator iteration {iteration + 1}, pending: {list(pending.keys())}")

        # Find ready tasks (all dependencies satisfied)
        ready = []
        for tid, task in pending.items():
            if all(dep in completed for dep in task.depends_on):
                ready.append(task)

        if not ready:
            # Check conditional tasks
            ready_conditionals = _evaluate_conditionals(task_plan, completed)
            if ready_conditionals:
                for ct in ready_conditionals:
                    pending[ct.id] = ct
                    if all(dep in completed for dep in ct.depends_on):
                        ready.append(ct)

            if not ready:
                trace_steps.append(
                    {
                        "name": f"brain.orchestrator.iteration_{iteration + 1}",
                        "endpoint": "internal",
                        "started_at": iter_started,
                        "ended_at": _now_iso(),
                        "duration_ms": round((time.monotonic() - iter_t0) * 1000, 2),
                        "status": "success",
                        "response_summary": {"action": "no_ready_tasks", "broke": True},
                    }
                )
                break

        # Execute ready tasks in parallel
        task_dicts = [t.model_dump() for t in ready]
        results = await execute_tasks(task_dicts)

        dispatched = [{"id": t.id, "skill": t.skill, "action": t.action} for t in ready]
        result_summaries = [
            {"task_id": r.task_id, "skill": r.skill, "status": r.status, "error": r.error} for r in results
        ]

        # Store results and remove from pending
        for result in results:
            completed[result.task_id] = result
            pending.pop(result.task_id, None)

        iter_trace = {
            "name": f"brain.orchestrator.iteration_{iteration + 1}",
            "endpoint": "internal",
            "started_at": iter_started,
            "ended_at": _now_iso(),
            "duration_ms": round((time.monotonic() - iter_t0) * 1000, 2),
            "status": "success",
            "request_summary": {"dispatched_tasks": dispatched},
            "response_summary": {"results": result_summaries, "remaining_pending": list(pending.keys())},
        }

        # If nothing pending, we're done
        if not pending:
            iter_trace["response_summary"]["action"] = "all_complete"
            trace_steps.append(iter_trace)
            break

        # Evaluate whether to continue
        if pending:
            decision = await _evaluate(completed, pending, task_plan)
            if decision.get("decision") == "ALL_COMPLETE":
                iter_trace["response_summary"]["action"] = "eval_all_complete"
                trace_steps.append(iter_trace)
                break
            else:
                iter_trace["response_summary"]["action"] = "continue"

        trace_steps.append(iter_trace)

    # Compose final response
    compose_started = _now_iso()
    compose_t0 = time.monotonic()
    response_text = await _compose(brain_input.user_text, completed)
    compose_duration = (time.monotonic() - compose_t0) * 1000
    trace_steps.append(
        {
            "name": "brain.orchestrator.compose",
            "endpoint": "internal",
            "started_at": compose_started,
            "ended_at": _now_iso(),
            "duration_ms": round(compose_duration, 2),
            "status": "success",
            "request_summary": {"completed_tasks": list(completed.keys())},
            "response_summary": {"response_text_preview": response_text[:100]},
        }
    )

    return response_text, trace_steps


def _evaluate_conditionals(task_plan: TaskPlan, completed: dict[str, AgentResult]) -> list:
    """Check conditional tasks whose conditions might be met."""
    ready = []
    for ct in task_plan.conditional_tasks:
        task = ct.task
        # Check if dependencies are met
        if all(dep in completed for dep in task.depends_on):
            # Check if dependent tasks succeeded
            dep_results = [completed[dep] for dep in task.depends_on if dep in completed]
            if all(r.status == "success" for r in dep_results):
                ready.append(task)
    return ready


async def _evaluate(
    completed: dict[str, AgentResult],
    pending: dict,
    task_plan: TaskPlan,
) -> dict:
    """Ask LLM whether to continue or stop."""
    results_str = json.dumps(
        {tid: {"skill": r.skill, "status": r.status, "data": r.data} for tid, r in completed.items()},
        indent=2,
    )
    remaining_str = json.dumps(
        {tid: {"skill": t.skill, "action": t.action} for tid, t in pending.items()},
        indent=2,
    )
    conditionals_str = json.dumps(
        [{"condition": c.condition, "task_id": c.task.id, "skill": c.task.skill} for c in task_plan.conditional_tasks],
        indent=2,
    )

    prompt = ORCHESTRATOR_EVAL_PROMPT.format(
        results=results_str,
        remaining=remaining_str,
        conditionals=conditionals_str,
    )
    messages = [{"role": "user", "content": prompt}]

    try:
        return await chat_json(messages, temperature=0.2)
    except Exception as e:
        logger.error(f"Eval failed: {e}")
        return {"decision": "ALL_COMPLETE"}


async def _compose(user_text: str, completed: dict[str, AgentResult]) -> str:
    """Compose final natural language response in JARVIS voice."""
    results_str = "\n".join(
        f"- {r.skill}: {json.dumps(r.data)}" if r.status == "success" else f"- {r.skill}: ERROR - {r.error}"
        for r in completed.values()
    )

    prompt = COMPOSE_PROMPT.format(user_text=user_text, results=results_str)
    messages = [{"role": "user", "content": prompt}]

    try:
        result = await chat(messages, temperature=0.7)
        return result.get("content", "I've completed your request, but I'm having trouble putting it into words.")
    except Exception as e:
        logger.error(f"Compose failed: {e}")
        # Fallback: concatenate results
        parts = []
        for r in completed.values():
            if r.status == "success":
                parts.append(f"{r.skill}: {json.dumps(r.data)}")
            elif r.status == "not_implemented":
                parts.append(f"I'm afraid {r.skill} isn't available yet.")
        return " ".join(parts) if parts else "I've processed your request."


if __name__ == "__main__":
    import asyncio

    from jarvis_common.models import BrainInput, TaskPlan

    async def demo():
        plan = TaskPlan(user_intent_summary="greeting", raw_response="Hello! How can I help?")
        brain_input = BrainInput(request_id="demo", user_text="Hello", auth_level="owner")
        text, steps = await orchestrate(plan, brain_input)
        print(f"Response: {text}")
        print(f"Trace steps: {len(steps)}")

    asyncio.run(demo())
