"""Tests for agents.tools.obsidian."""

from unittest.mock import patch

from agents.tools.obsidian import ListNotesTool, ReadNoteTool, SearchNotesTool, WriteNoteTool


class TestObsidianTools:
    def test_write_and_read(self, tmp_path):
        with patch("agents.tools.obsidian.VAULT_PATH", tmp_path):
            result = WriteNoteTool().execute(title="test_note", content="# Hello\nWorld")
            assert result["written"] == len("# Hello\nWorld")

            result = ReadNoteTool().execute(title="test_note")
            assert result["title"] == "test_note"
            assert "Hello" in result["content"]

    def test_read_missing(self, tmp_path):
        with patch("agents.tools.obsidian.VAULT_PATH", tmp_path):
            result = ReadNoteTool().execute(title="nonexistent")
            assert "error" in result

    def test_search(self, tmp_path):
        with patch("agents.tools.obsidian.VAULT_PATH", tmp_path):
            WriteNoteTool().execute(title="note1", content="Python programming")
            WriteNoteTool().execute(title="note2", content="Java programming")
            WriteNoteTool().execute(title="note3", content="Cooking recipes")

            result = SearchNotesTool().execute(query="programming")
            assert len(result["results"]) == 2

    def test_list(self, tmp_path):
        with patch("agents.tools.obsidian.VAULT_PATH", tmp_path):
            WriteNoteTool().execute(title="a", content="A")
            WriteNoteTool().execute(title="b", content="B")

            result = ListNotesTool().execute()
            assert len(result["notes"]) == 2
