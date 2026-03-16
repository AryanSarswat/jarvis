"""Deterministic DAG scheduler — topological sort + parallel dispatch."""

from __future__ import annotations

import asyncio
import logging
from collections import defaultdict
from collections.abc import Callable, Coroutine
from typing import Any

from jarvis_common.models import DAGNode, ExecutionDAG, NodeResult
from langsmith import traceable

from brain.agent_executor import execute_node

logger = logging.getLogger("brain.orchestrator")

# Optional async callbacks for verbose status updates
NodeCallback = Callable[[DAGNode], Coroutine[Any, Any, None]]
NodeResultCallback = Callable[[DAGNode, NodeResult], Coroutine[Any, Any, None]]


@traceable(run_type="chain", name="brain.orchestrator")
async def execute_dag(
    dag: ExecutionDAG,
    on_node_start: NodeCallback | None = None,
    on_node_complete: NodeResultCallback | None = None,
) -> dict[str, NodeResult]:
    """Execute DAG nodes in topological order with parallel dispatch for independent nodes."""
    if not dag.nodes:
        return {}

    results: dict[str, NodeResult] = {}
    nodes_by_id: dict[str, DAGNode] = {n.id: n for n in dag.nodes}

    # Build in-degree map
    in_degree: dict[str, int] = {n.id: 0 for n in dag.nodes}
    dependents: dict[str, list[str]] = defaultdict(list)
    for node in dag.nodes:
        for dep in node.depends_on:
            in_degree[node.id] += 1
            dependents[dep].append(node.id)

    # Queue starts with zero in-degree nodes
    ready: list[str] = [nid for nid, deg in in_degree.items() if deg == 0]

    while ready:
        # Fire node-start callbacks before dispatch
        if on_node_start:
            for nid in ready:
                await on_node_start(nodes_by_id[nid])

        # Dispatch all ready nodes in parallel
        logger.info(f"Dispatching nodes: {ready}")
        coros = [_dispatch_node(nodes_by_id[nid], results) for nid in ready]
        batch_results = await asyncio.gather(*coros)

        # Store results and find newly ready nodes
        next_ready: list[str] = []
        for node_result in batch_results:
            results[node_result.node_id] = node_result

            if on_node_complete:
                await on_node_complete(nodes_by_id[node_result.node_id], node_result)

            # Decrement in-degrees of dependents
            for dependent_id in dependents[node_result.node_id]:
                in_degree[dependent_id] -= 1
                if in_degree[dependent_id] == 0:
                    next_ready.append(dependent_id)

        ready = next_ready

    # Check for unprocessed nodes (cycle detection)
    unprocessed = set(nodes_by_id.keys()) - set(results.keys())
    if unprocessed:
        logger.error(f"Unprocessed nodes (possible cycle): {unprocessed}")
        for nid in unprocessed:
            results[nid] = NodeResult(
                node_id=nid,
                skill=nodes_by_id[nid].skill,
                status="error",
                error="Node could not be scheduled (dependency cycle)",
            )

    return results


async def _dispatch_node(node: DAGNode, completed: dict[str, NodeResult]) -> NodeResult:
    """Dispatch a single node, passing completed results as context."""
    # Build context from completed dependencies
    context = {}
    for dep_id in node.depends_on:
        if dep_id in completed:
            dep_result = completed[dep_id]
            context[dep_id] = {"skill": dep_result.skill, "status": dep_result.status, "data": dep_result.data}

    return await execute_node(node, context)
