"""DAG-based planner — produces an ExecutionDAG from user text + RAG selection."""

from __future__ import annotations

import json
import logging

from jarvis_common.llm_client import chat_json
from jarvis_common.models import ExecutionDAG, RAGSelection
from langsmith import traceable

from brain.model_router import get_model
from brain.prompts import PLANNER_SYSTEM_PROMPT
from brain.registry import get_catalog

logger = logging.getLogger("brain.planner")


@traceable(run_type="chain", name="brain.planner")
async def plan(user_text: str, rag: RAGSelection, auth_level: str) -> ExecutionDAG:
    """Produce an ExecutionDAG for the user query using RAG-selected tools/agents."""
    catalog = get_catalog()

    # Build filtered lists from RAG selection
    selected_tools = []
    for tool_name in rag.tools:
        if tool_name in catalog["tools"]:
            selected_tools.append(f"- {tool_name}: {catalog['tools'][tool_name]['description']}")
    selected_tools_str = "\n".join(selected_tools) if selected_tools else "None selected"

    selected_agents = []
    for agent_name in rag.agents:
        if agent_name in catalog["agents"]:
            info = catalog["agents"][agent_name]
            tool_names = [t["name"] for t in info["tools"]]
            selected_agents.append(f"- {agent_name}: tools={tool_names}, implemented={info['implemented']}")
    selected_agents_str = "\n".join(selected_agents) if selected_agents else "None selected"

    prompt = PLANNER_SYSTEM_PROMPT.format(
        selected_tools=selected_tools_str,
        selected_agents=selected_agents_str,
    )

    messages = [
        {"role": "system", "content": prompt},
        {"role": "user", "content": user_text},
    ]

    try:
        result = await chat_json(messages, model=get_model("large"), temperature=0.3)
        logger.info(f"Planner output: {json.dumps(result)[:200]}")
        return ExecutionDAG(**result)
    except Exception as e:
        logger.error(f"Planner failed: {e}")
        return ExecutionDAG(
            user_intent_summary=user_text,
            raw_response="I'm having a bit of trouble processing that. Could you rephrase?",
        )
