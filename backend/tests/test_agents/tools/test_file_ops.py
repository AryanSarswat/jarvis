"""Tests for agents.tools.file_ops."""

from unittest.mock import patch

from agents.tools.file_ops import (
    ListDirectoryTool,
    ReadFileTool,
    SearchFilesTool,
    WriteFileTool,
    _is_allowed,
)


class TestIsAllowed:
    def test_home_allowed(self):
        import os

        home = os.path.expanduser("~")
        assert _is_allowed(f"{home}/test.txt") is True

    def test_root_disallowed(self):
        assert _is_allowed("/etc/passwd") is False


class TestReadFileTool:
    def test_read_existing(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_text("hello world")
        with patch("agents.tools.file_ops.ALLOWED_DIRS", [tmp_path]):
            result = ReadFileTool().execute(path=str(f))
        assert result["content"] == "hello world"
        assert result["size"] == 11

    def test_read_missing(self, tmp_path):
        with patch("agents.tools.file_ops.ALLOWED_DIRS", [tmp_path]):
            result = ReadFileTool().execute(path=str(tmp_path / "nope.txt"))
        assert "error" in result

    def test_read_disallowed(self):
        result = ReadFileTool().execute(path="/etc/passwd")
        assert "error" in result
        assert "denied" in result["error"].lower()


class TestWriteFileTool:
    def test_write(self, tmp_path):
        f = tmp_path / "out.txt"
        with patch("agents.tools.file_ops.ALLOWED_DIRS", [tmp_path]):
            result = WriteFileTool().execute(path=str(f), content="test data")
        assert result["written"] == 9
        assert f.read_text() == "test data"


class TestListDirectoryTool:
    def test_list(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        (tmp_path / "b.txt").write_text("b")
        with patch("agents.tools.file_ops.ALLOWED_DIRS", [tmp_path]):
            result = ListDirectoryTool().execute(path=str(tmp_path))
        assert len(result["entries"]) == 2


class TestSearchFilesTool:
    def test_search(self, tmp_path):
        (tmp_path / "foo.py").write_text("code")
        (tmp_path / "bar.txt").write_text("text")
        with patch("agents.tools.file_ops.ALLOWED_DIRS", [tmp_path]):
            result = SearchFilesTool().execute(pattern="*.py", path=str(tmp_path))
        assert len(result["matches"]) == 1
