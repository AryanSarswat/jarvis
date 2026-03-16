"""Tests for brain.planner."""

from unittest.mock import AsyncMock, patch

from jarvis_common.models import RAGSelection


class TestPlan:
    @patch("brain.planner.get_catalog", return_value={"agents": {}, "tools": {}})
    @patch("brain.planner.chat_json", new_callable=AsyncMock)
    async def test_success(self, mock_chat_json, mock_catalog):
        mock_chat_json.return_value = {
            "user_intent_summary": "weather check",
            "nodes": [
                {
                    "id": "n1",
                    "type": "tool_call",
                    "skill": "weather",
                    "intent": "get weather",
                    "tools": ["get_current_weather"],
                }
            ],
        }
        from brain.planner import plan

        rag = RAGSelection(tools=["get_current_weather"], agents=["weather"], reasoning="weather query")
        dag = await plan("What's the weather?", rag, "owner")
        assert dag.user_intent_summary == "weather check"
        assert len(dag.nodes) == 1
        assert dag.raw_response is None

    @patch("brain.planner.get_catalog", return_value={"agents": {}, "tools": {}})
    @patch("brain.planner.chat_json", new_callable=AsyncMock, side_effect=Exception("LLM down"))
    async def test_fallback_on_error(self, mock_chat_json, mock_catalog):
        from brain.planner import plan

        rag = RAGSelection(reasoning="test")
        dag = await plan("test", rag, "owner")
        assert dag.raw_response is not None
