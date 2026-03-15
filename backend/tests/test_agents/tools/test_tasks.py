"""Tests for agents.tools.tasks."""

from unittest.mock import patch

from agents.tools.tasks import CompleteTaskTool, CreateTaskTool, ListTasksTool


class TestTaskTools:
    def test_create_and_list(self, tmp_path):
        tmp_file = tmp_path / "tasks.json"
        with patch("agents.tools.tasks.TASKS_FILE", tmp_file):
            result = CreateTaskTool().execute(title="Buy groceries", priority=2)
            assert "created" in result
            assert result["created"]["title"] == "Buy groceries"
            assert result["created"]["id"] == 1

            result = CreateTaskTool().execute(title="Walk dog", priority=1)
            assert result["created"]["id"] == 2

            result = ListTasksTool().execute()
            assert result["active"] == 2
            assert result["tasks"][0]["priority"] == 1  # sorted by priority

    def test_complete_task(self, tmp_path):
        tmp_file = tmp_path / "tasks.json"
        with patch("agents.tools.tasks.TASKS_FILE", tmp_file):
            CreateTaskTool().execute(title="Test task")
            result = CompleteTaskTool().execute(id=1)
            assert "completed" in result
            assert result["completed"]["completed"] is True

            result = ListTasksTool().execute()
            assert result["active"] == 0

    def test_complete_invalid_id(self, tmp_path):
        tmp_file = tmp_path / "tasks.json"
        with patch("agents.tools.tasks.TASKS_FILE", tmp_file):
            result = CompleteTaskTool().execute(id=999)
            assert "error" in result
