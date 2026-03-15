"""Tests for agents.tools.common."""

from agents.tools.common import GetCurrentTimeTool, GetUserProfileTool


class TestGetCurrentTimeTool:
    def test_execute(self):
        result = GetCurrentTimeTool().execute()
        assert "utc" in result
        assert "local" in result
        assert "date" in result
        assert "time" in result
        assert "day_of_week" in result


class TestGetUserProfileTool:
    def test_execute(self):
        result = GetUserProfileTool().execute()
        assert result["user_id"] == "aryan"
        assert result["name"] == "Aryan"
        assert "preferences" in result
