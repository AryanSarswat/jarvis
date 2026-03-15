"""Agents service — generic agent executor."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from jarvis_common.models import AgentResult, AgentTask

from agents.registry import get_agent, init_registry, list_agents


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_registry()
    yield


app = FastAPI(title="JARVIS Agents Service", lifespan=lifespan)


@app.post("/execute", response_model=AgentResult)
async def execute(task: AgentTask):
    """Route task to the correct agent by skill name."""
    agent = get_agent(task.skill)
    if agent is None:
        return AgentResult(
            task_id=task.task_id,
            skill=task.skill,
            status="error",
            error=f"Unknown agent: {task.skill}",
        )
    return await agent.execute(task)


@app.get("/agents")
async def agents_list():
    """List all registered agents."""
    return {"agents": list_agents()}


@app.get("/health")
async def health():
    return {"status": "ok", "service": "agents"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8004)
