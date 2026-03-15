"""Dispatch tasks to the agents service in parallel."""

from __future__ import annotations

import asyncio
import logging

import httpx
from jarvis_common.config import get_service_url
from jarvis_common.models import AgentResult, AgentTask

logger = logging.getLogger("brain.agent_executor")

AGENT_TIMEOUT = 30.0


async def execute_tasks(tasks: list[dict]) -> list[AgentResult]:
    """Fire tasks to agents service in parallel, return results."""
    if not tasks:
        return []

    async with httpx.AsyncClient(timeout=AGENT_TIMEOUT) as client:
        coros = [_execute_one(client, t) for t in tasks]
        return await asyncio.gather(*coros)


async def _execute_one(client: httpx.AsyncClient, task: dict) -> AgentResult:
    """Execute a single agent task via HTTP."""
    url = f"{get_service_url('agents')}/execute"
    agent_task = AgentTask(
        task_id=task["id"],
        skill=task["skill"],
        action=task["action"],
        context=task.get("context", {}),
    )
    try:
        resp = await client.post(url, json=agent_task.model_dump())
        resp.raise_for_status()
        return AgentResult(**resp.json())
    except Exception as e:
        logger.error(f"Task {task['id']} ({task['skill']}) failed: {e}")
        return AgentResult(
            task_id=task["id"],
            skill=task["skill"],
            status="error",
            error=str(e),
        )


if __name__ == "__main__":
    import asyncio

    async def demo():
        tasks = [{"id": "t1", "skill": "weather", "action": "Get weather in NYC"}]
        results = await execute_tasks(tasks)
        for r in results:
            print(f"Task {r.task_id}: {r.status} - {r.data or r.error}")

    asyncio.run(demo())
