"""Tests for brain.tools.app_control."""

from unittest.mock import MagicMock, patch

from brain.tools.app_control import CloseAppTool, ListRunningAppsTool, OpenAppTool


class TestOpenAppTool:
    @patch("brain.tools.app_control.platform.system", return_value="Darwin")
    @patch("brain.tools.app_control.subprocess.Popen")
    def test_open_macos(self, mock_popen, mock_sys):
        result = OpenAppTool().execute(name="Safari")
        assert result == {"opened": "Safari"}
        mock_popen.assert_called_once()

    @patch("brain.tools.app_control.platform.system", return_value="Windows")
    def test_unsupported_platform(self, mock_sys):
        result = OpenAppTool().execute(name="app")
        assert "error" in result


class TestCloseAppTool:
    @patch("brain.tools.app_control.platform.system", return_value="Darwin")
    @patch("brain.tools.app_control.subprocess.run")
    def test_close_macos(self, mock_run, mock_sys):
        mock_run.return_value = MagicMock()
        result = CloseAppTool().execute(name="Safari")
        assert result == {"closed": "Safari"}


class TestListRunningAppsTool:
    @patch("brain.tools.app_control.platform.system", return_value="Darwin")
    @patch("brain.tools.app_control.subprocess.run")
    def test_list_macos(self, mock_run, mock_sys):
        mock_run.return_value = MagicMock(stdout="Finder, Safari, Terminal")
        result = ListRunningAppsTool().execute()
        assert "apps" in result
