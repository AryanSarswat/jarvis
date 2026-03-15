"""Tests for brain.orchestrator."""

from unittest.mock import AsyncMock, patch

import pytest
from brain.orchestrator import _evaluate_conditionals, orchestrate
from jarvis_common.models import AgentResult, BrainInput, TaskItem, TaskPlan


@pytest.fixture
def brain_input():
    return BrainInput(request_id="r1", user_text="test", auth_level="owner")


class TestOrchestrate:
    async def test_raw_response_bypass(self, brain_input):
        plan = TaskPlan(user_intent_summary="chat", raw_response="Hello!", tasks=[])
        text, steps = await orchestrate(plan, brain_input)
        assert text == "Hello!"
        assert steps == []

    @patch("brain.orchestrator._compose", new_callable=AsyncMock, return_value="Done!")
    @patch("brain.orchestrator.execute_tasks", new_callable=AsyncMock)
    async def test_single_task(self, mock_exec, mock_compose, brain_input):
        mock_exec.return_value = [
            AgentResult(task_id="t1", skill="weather", status="success", data={"temp": 72}),
        ]
        plan = TaskPlan(
            user_intent_summary="weather",
            tasks=[TaskItem(id="t1", skill="weather", action="get weather")],
        )
        text, steps = await orchestrate(plan, brain_input)
        assert text == "Done!"
        mock_exec.assert_called_once()


class TestEvaluateConditionals:
    def test_returns_ready_tasks(self):
        from jarvis_common.models import ConditionalTask

        completed = {
            "t1": AgentResult(task_id="t1", skill="weather", status="success"),
        }
        plan = TaskPlan(
            user_intent_summary="test",
            conditional_tasks=[
                ConditionalTask(
                    condition="weather done",
                    task=TaskItem(id="t2", skill="news", action="get news", depends_on=["t1"]),
                ),
            ],
        )
        ready = _evaluate_conditionals(plan, completed)
        assert len(ready) == 1
        assert ready[0].id == "t2"

    def test_returns_empty_when_deps_not_met(self):
        from jarvis_common.models import ConditionalTask

        plan = TaskPlan(
            user_intent_summary="test",
            conditional_tasks=[
                ConditionalTask(
                    condition="weather done",
                    task=TaskItem(id="t2", skill="news", action="get news", depends_on=["t1"]),
                ),
            ],
        )
        ready = _evaluate_conditionals(plan, {})
        assert ready == []

    def test_returns_empty_when_dep_failed(self):
        from jarvis_common.models import ConditionalTask

        completed = {
            "t1": AgentResult(task_id="t1", skill="weather", status="error", error="fail"),
        }
        plan = TaskPlan(
            user_intent_summary="test",
            conditional_tasks=[
                ConditionalTask(
                    condition="weather done",
                    task=TaskItem(id="t2", skill="news", action="get news", depends_on=["t1"]),
                ),
            ],
        )
        ready = _evaluate_conditionals(plan, completed)
        assert ready == []
