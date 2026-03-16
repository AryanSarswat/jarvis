"""Local agent/tool execution — replaces HTTP dispatch to agents service."""

from __future__ import annotations

import json
import logging

from jarvis_common.models import AgentTask, DAGNode, NodeResult
from langsmith import traceable

from brain.registry import get_agent

logger = logging.getLogger("brain.agent_executor")


@traceable(run_type="chain", name="brain.execute_node")
async def execute_node(node: DAGNode, context: dict) -> NodeResult:
    """Execute a DAG node locally — either as a tool_call or subagent."""
    if node.type == "tool_call":
        return await _execute_tool_call(node, context)
    elif node.type == "subagent":
        return await _execute_subagent(node, context)
    else:
        return NodeResult(
            node_id=node.id,
            skill=node.skill,
            status="error",
            error=f"Unknown node type: {node.type}",
        )


async def _execute_tool_call(node: DAGNode, context: dict) -> NodeResult:
    """Execute a single-tool node by directly calling the tool."""
    if not node.tools:
        return NodeResult(node_id=node.id, skill=node.skill, status="error", error="No tools specified for tool_call")

    # Use the agent's tool-use loop for tool_call nodes too,
    # since the LLM needs to map the intent to tool arguments
    agent = get_agent(node.skill)
    if agent is None:
        return NodeResult(node_id=node.id, skill=node.skill, status="error", error=f"Unknown agent: {node.skill}")

    action = node.intent
    if context:
        action += f"\n\nContext from prior steps:\n{json.dumps(context, indent=2)}"

    task = AgentTask(task_id=node.id, skill=node.skill, action=action)
    result = await agent.execute(task)

    return NodeResult(
        node_id=node.id,
        skill=node.skill,
        status=result.status,
        data=result.data,
        error=result.error,
    )


async def _execute_subagent(node: DAGNode, context: dict) -> NodeResult:
    """Execute a subagent node using the full BaseAgent tool loop."""
    agent = get_agent(node.skill)
    if agent is None:
        return NodeResult(node_id=node.id, skill=node.skill, status="error", error=f"Unknown agent: {node.skill}")

    # Build action from intent + task_instructions + context
    action = node.intent
    if node.task_instructions:
        action += f"\n\nAdditional instructions:\n{node.task_instructions}"
    if context:
        action += f"\n\nContext from prior steps:\n{json.dumps(context, indent=2)}"

    task = AgentTask(task_id=node.id, skill=node.skill, action=action)
    result = await agent.execute(task)

    return NodeResult(
        node_id=node.id,
        skill=node.skill,
        status=result.status,
        data=result.data,
        error=result.error,
    )
