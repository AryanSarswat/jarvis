"""Tests for brain.agent_executor (local dispatch)."""

from unittest.mock import AsyncMock, patch

from brain.agent_executor import execute_node
from jarvis_common.models import AgentResult, DAGNode


class TestExecuteNode:
    @patch("brain.agent_executor.get_agent")
    async def test_tool_call_success(self, mock_get_agent):
        mock_agent = AsyncMock()
        mock_agent.execute.return_value = AgentResult(
            task_id="n1", skill="weather", status="success", data={"temp": 72}
        )
        mock_get_agent.return_value = mock_agent

        node = DAGNode(id="n1", type="tool_call", skill="weather", intent="get weather", tools=["get_current_weather"])
        result = await execute_node(node, {})
        assert result.status == "success"
        assert result.data["temp"] == 72

    @patch("brain.agent_executor.get_agent")
    async def test_subagent_success(self, mock_get_agent):
        mock_agent = AsyncMock()
        mock_agent.execute.return_value = AgentResult(
            task_id="n1", skill="news", status="success", data={"headlines": []}
        )
        mock_get_agent.return_value = mock_agent

        node = DAGNode(id="n1", type="subagent", skill="news", intent="get news")
        result = await execute_node(node, {})
        assert result.status == "success"

    @patch("brain.agent_executor.get_agent", return_value=None)
    async def test_unknown_agent(self, mock_get_agent):
        node = DAGNode(id="n1", type="tool_call", skill="unknown", intent="do thing", tools=["some_tool"])
        result = await execute_node(node, {})
        assert result.status == "error"
        assert "Unknown agent" in result.error

    async def test_unknown_node_type(self):
        node = DAGNode(id="n1", type="invalid", skill="test", intent="test")
        result = await execute_node(node, {})
        assert result.status == "error"
        assert "Unknown node type" in result.error

    async def test_tool_call_no_tools(self):
        node = DAGNode(id="n1", type="tool_call", skill="test", intent="test", tools=[])
        result = await execute_node(node, {})
        assert result.status == "error"
        assert "No tools specified" in result.error
