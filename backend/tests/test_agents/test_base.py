"""Tests for agents.base."""

from unittest.mock import AsyncMock, patch

import pytest
from agents.base import BaseAgent, Tool
from jarvis_common.models import AgentTask


class DummyTool(Tool):
    name = "dummy"
    description = "A dummy tool"
    parameters = {"type": "object", "properties": {"x": {"type": "string"}}, "required": ["x"]}

    def execute(self, x: str = "", **kwargs):
        return {"result": f"got {x}"}


class TestTool:
    def test_schema(self):
        t = DummyTool()
        schema = t.schema()
        assert schema["type"] == "function"
        assert schema["function"]["name"] == "dummy"
        assert schema["function"]["description"] == "A dummy tool"

    def test_base_execute_raises(self):
        t = Tool()
        with pytest.raises(NotImplementedError):
            t.execute()


class TestBaseAgent:
    def _make_agent(self, is_stub=False, tools=None):
        return BaseAgent(
            name="test",
            skill_prompt="You are a test agent.",
            tools=tools or [DummyTool()],
            common_tools=[],
            is_stub=is_stub,
        )

    def _make_task(self):
        return AgentTask(task_id="t1", skill="test", action="do something")

    async def test_stub_returns_not_implemented(self):
        agent = self._make_agent(is_stub=True)
        result = await agent.execute(self._make_task())
        assert result.status == "not_implemented"
        assert "not yet implemented" in result.data["message"]

    @patch("agents.base.chat", new_callable=AsyncMock)
    async def test_direct_answer(self, mock_chat):
        mock_chat.return_value = {"role": "assistant", "content": '{"answer": "42"}'}
        agent = self._make_agent()
        result = await agent.execute(self._make_task())
        assert result.status == "success"
        assert result.data["answer"] == "42"

    @patch("agents.base.chat", new_callable=AsyncMock)
    async def test_tool_call_loop(self, mock_chat):
        # First call: LLM requests tool
        mock_chat.side_effect = [
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "tc1",
                        "function": {"name": "dummy", "arguments": '{"x": "hello"}'},
                    }
                ],
            },
            # Second call: LLM gives final answer
            {"role": "assistant", "content": '{"done": true}'},
        ]
        agent = self._make_agent()
        result = await agent.execute(self._make_task())
        assert result.status == "success"
        assert mock_chat.call_count == 2

    @patch("agents.base.chat", new_callable=AsyncMock)
    async def test_unknown_tool(self, mock_chat):
        mock_chat.side_effect = [
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "tc1",
                        "function": {"name": "nonexistent", "arguments": "{}"},
                    }
                ],
            },
            {"role": "assistant", "content": "done"},
        ]
        agent = self._make_agent()
        result = await agent.execute(self._make_task())
        assert result.status == "success"

    @patch("agents.base.chat", new_callable=AsyncMock)
    async def test_max_iterations(self, mock_chat):
        # Always return tool calls, never a direct answer
        mock_chat.return_value = {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": "tc1",
                    "function": {"name": "dummy", "arguments": '{"x": "loop"}'},
                }
            ],
        }
        agent = self._make_agent()
        result = await agent.execute(self._make_task())
        assert result.status == "success"
        assert "max tool iterations" in result.data.get("response", "")

    @patch("agents.base.chat", new_callable=AsyncMock, side_effect=Exception("LLM error"))
    async def test_exception_handling(self, mock_chat):
        agent = self._make_agent()
        result = await agent.execute(self._make_task())
        assert result.status == "error"
        assert "LLM error" in result.error
