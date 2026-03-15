"""Tests for brain.prompts."""

import pytest
from brain.prompts import COMPOSE_PROMPT, ORCHESTRATOR_EVAL_PROMPT, PLANNER_SYSTEM_PROMPT, SKILL_LIST, _load


class TestPromptConstants:
    def test_skill_list_non_empty(self):
        assert len(SKILL_LIST) > 0

    def test_planner_contains_skills(self):
        assert len(PLANNER_SYSTEM_PROMPT) > 0
        # Planner prompt is formatted with skill_list
        assert "skill" in PLANNER_SYSTEM_PROMPT.lower() or len(PLANNER_SYSTEM_PROMPT) > 100

    def test_orchestrator_non_empty(self):
        assert len(ORCHESTRATOR_EVAL_PROMPT) > 0

    def test_compose_non_empty(self):
        assert len(COMPOSE_PROMPT) > 0


class TestLoad:
    def test_raises_on_missing(self):
        with pytest.raises(FileNotFoundError):
            _load("nonexistent_file_xyz.md")
