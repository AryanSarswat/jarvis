"""Tests for agents.tools.process."""

from agents.tools.process import GetSystemInfoTool, ListProcessesTool


class TestListProcessesTool:
    def test_returns_processes(self):
        result = ListProcessesTool().execute(count=5)
        assert "processes" in result
        assert isinstance(result["processes"], list)


class TestGetSystemInfoTool:
    def test_returns_info(self):
        result = GetSystemInfoTool().execute()
        assert "cpu_percent" in result
        assert "memory" in result
        assert "disk" in result
        assert "total_gb" in result["memory"]
