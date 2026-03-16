"""Tests for brain.orchestrator (DAG scheduler)."""

from unittest.mock import AsyncMock, patch

from brain.orchestrator import execute_dag
from jarvis_common.models import DAGNode, ExecutionDAG, NodeResult


class TestExecuteDAG:
    async def test_empty_dag(self):
        dag = ExecutionDAG(user_intent_summary="test", nodes=[])
        results = await execute_dag(dag)
        assert results == {}

    @patch("brain.orchestrator.execute_node", new_callable=AsyncMock)
    async def test_single_node(self, mock_exec):
        mock_exec.return_value = NodeResult(node_id="n1", skill="weather", status="success", data={"temp": 72})
        dag = ExecutionDAG(
            user_intent_summary="weather",
            nodes=[DAGNode(id="n1", type="tool_call", skill="weather", intent="get weather")],
        )
        results = await execute_dag(dag)
        assert "n1" in results
        assert results["n1"].status == "success"

    @patch("brain.orchestrator.execute_node", new_callable=AsyncMock)
    async def test_parallel_nodes(self, mock_exec):
        mock_exec.side_effect = [
            NodeResult(node_id="n1", skill="weather", status="success", data={"temp": 72}),
            NodeResult(node_id="n2", skill="news", status="success", data={"headlines": []}),
        ]
        dag = ExecutionDAG(
            user_intent_summary="weather and news",
            nodes=[
                DAGNode(id="n1", type="tool_call", skill="weather", intent="get weather"),
                DAGNode(id="n2", type="tool_call", skill="news", intent="get news"),
            ],
        )
        results = await execute_dag(dag)
        assert len(results) == 2
        # Both dispatched in parallel (same batch)
        assert mock_exec.call_count == 2

    @patch("brain.orchestrator.execute_node", new_callable=AsyncMock)
    async def test_sequential_nodes(self, mock_exec):
        mock_exec.side_effect = [
            NodeResult(node_id="n1", skill="weather", status="success", data={"temp": 72}),
            NodeResult(node_id="n2", skill="news", status="success", data={"headlines": []}),
        ]
        dag = ExecutionDAG(
            user_intent_summary="weather then news",
            nodes=[
                DAGNode(id="n1", type="tool_call", skill="weather", intent="get weather"),
                DAGNode(id="n2", type="tool_call", skill="news", intent="get news", depends_on=["n1"]),
            ],
        )
        results = await execute_dag(dag)
        assert len(results) == 2
        # n2 ran after n1 (two separate batches)
        assert mock_exec.call_count == 2
