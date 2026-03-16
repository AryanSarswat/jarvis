"""Tests for brain.prompts."""

import pytest
from brain.prompts import PLANNER_SYSTEM_PROMPT, RAG_SYSTEM_PROMPT, RENDERER_PROMPT, VERIFIER_PROMPT, _load


class TestPromptConstants:
    def test_rag_non_empty(self):
        assert len(RAG_SYSTEM_PROMPT) > 0
        assert "agent_catalog" in RAG_SYSTEM_PROMPT or "tool_catalog" in RAG_SYSTEM_PROMPT

    def test_planner_non_empty(self):
        assert len(PLANNER_SYSTEM_PROMPT) > 0
        assert "selected_tools" in PLANNER_SYSTEM_PROMPT or "DAG" in PLANNER_SYSTEM_PROMPT

    def test_verifier_non_empty(self):
        assert len(VERIFIER_PROMPT) > 0
        assert "satisfied" in VERIFIER_PROMPT

    def test_renderer_non_empty(self):
        assert len(RENDERER_PROMPT) > 0
        assert "JARVIS" in RENDERER_PROMPT


class TestLoad:
    def test_raises_on_missing(self):
        with pytest.raises(FileNotFoundError):
            _load("nonexistent_file_xyz.md")
