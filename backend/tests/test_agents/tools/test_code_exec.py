"""Tests for agents.tools.code_exec."""

from agents.tools.code_exec import RunPythonCodeTool


class TestRunPythonCodeTool:
    def test_simple_code(self):
        result = RunPythonCodeTool().execute(code="print('hello')")
        assert result["stdout"].strip() == "hello"
        assert result["returncode"] == 0

    def test_error_code(self):
        result = RunPythonCodeTool().execute(code="raise ValueError('oops')")
        assert result["returncode"] != 0
        assert "oops" in result["stderr"]

    def test_timeout(self):
        result = RunPythonCodeTool().execute(code="import time; time.sleep(30)")
        assert "error" in result
        assert "timed out" in result["error"]
