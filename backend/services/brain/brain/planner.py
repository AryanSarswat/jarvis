"""Intent classification and task decomposition via LLM."""

from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone

from jarvis_common.llm_client import chat_json
from jarvis_common.models import TaskPlan

from brain.prompts import PLANNER_SYSTEM_PROMPT

logger = logging.getLogger("brain.planner")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


async def plan(user_text: str, auth_level: str, user_id: str | None = None) -> tuple[TaskPlan, dict]:
    """Analyze user text and produce a (TaskPlan, trace_info) tuple."""
    t0 = time.monotonic()

    messages = [
        {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
        {"role": "user", "content": user_text},
    ]

    try:
        result = await chat_json(messages, temperature=0.3)
        logger.info(f"Planner output: {json.dumps(result)[:200]}")
        task_plan = TaskPlan(**result)
        duration_ms = round((time.monotonic() - t0) * 1000, 2)
        trace_info = {
            "intent": task_plan.user_intent_summary,
            "task_count": len(task_plan.tasks),
            "has_raw_response": task_plan.raw_response is not None,
            "duration_ms": duration_ms,
        }
        return task_plan, trace_info
    except Exception as e:
        logger.error(f"Planner failed: {e}")
        duration_ms = round((time.monotonic() - t0) * 1000, 2)
        task_plan = TaskPlan(
            user_intent_summary=user_text,
            raw_response="I'm having a bit of trouble processing that. Could you rephrase?",
        )
        trace_info = {
            "intent": user_text,
            "task_count": 0,
            "has_raw_response": True,
            "error": str(e),
            "duration_ms": duration_ms,
        }
        return task_plan, trace_info


if __name__ == "__main__":
    import asyncio

    async def demo():
        task_plan, trace = await plan("What's the weather in New York?", "owner", "aryan")
        print(f"Intent: {task_plan.user_intent_summary}")
        print(f"Tasks: {len(task_plan.tasks)}")
        print(f"Raw response: {task_plan.raw_response}")
        print(f"Trace: {trace}")

    asyncio.run(demo())
