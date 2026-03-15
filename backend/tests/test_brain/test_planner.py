"""Tests for brain.planner."""

from unittest.mock import AsyncMock, patch


class TestPlan:
    @patch("brain.planner.chat_json", new_callable=AsyncMock)
    async def test_success(self, mock_chat_json):
        mock_chat_json.return_value = {
            "user_intent_summary": "weather check",
            "tasks": [{"id": "t1", "skill": "weather", "action": "get weather"}],
        }
        from brain.planner import plan

        task_plan, trace = await plan("What's the weather?", "owner", "aryan")
        assert task_plan.user_intent_summary == "weather check"
        assert len(task_plan.tasks) == 1
        assert trace["task_count"] == 1
        assert "duration_ms" in trace

    @patch("brain.planner.chat_json", new_callable=AsyncMock, side_effect=Exception("LLM down"))
    async def test_fallback_on_error(self, mock_chat_json):
        from brain.planner import plan

        task_plan, trace = await plan("test", "owner")
        assert task_plan.raw_response is not None
        assert trace["has_raw_response"] is True
        assert "error" in trace
