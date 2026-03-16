"""Tests for brain.registry."""

from unittest.mock import patch

import brain.registry as reg_mod


class TestRegisterTools:
    def test_populates_registry(self):
        reg_mod.TOOL_REGISTRY.clear()
        reg_mod._register_tools()
        assert "get_current_time" in reg_mod.TOOL_REGISTRY
        assert "get_user_profile" in reg_mod.TOOL_REGISTRY
        assert "get_current_weather" in reg_mod.TOOL_REGISTRY
        assert len(reg_mod.TOOL_REGISTRY) > 10


class TestInitRegistry:
    def test_creates_agents(self):
        reg_mod.TOOL_REGISTRY.clear()
        reg_mod._agents.clear()
        test_config = {
            "agents": {
                "common_tools": ["get_current_time"],
                "registry": {
                    "test_agent": {
                        "skill": "nonexistent.md",
                        "tools": ["get_current_time"],
                        "implemented": True,
                    },
                },
            },
        }
        with patch("brain.registry.get_config", return_value=test_config):
            reg_mod.init_registry()
        assert "test_agent" in reg_mod._agents
        agent = reg_mod._agents["test_agent"]
        assert not agent.is_stub


class TestGetAgent:
    def test_returns_agent(self):
        reg_mod._agents.clear()
        from brain.base import BaseAgent

        agent = BaseAgent("test", "prompt", [], [], is_stub=True)
        reg_mod._agents["test"] = agent
        assert reg_mod.get_agent("test") is agent

    def test_returns_none_for_unknown(self):
        reg_mod._agents.clear()
        assert reg_mod.get_agent("nope") is None


class TestGetTool:
    def test_returns_tool(self):
        reg_mod.TOOL_REGISTRY.clear()
        reg_mod._register_tools()
        tool = reg_mod.get_tool("get_current_time")
        assert tool is not None
        assert tool.name == "get_current_time"

    def test_returns_none_for_unknown(self):
        assert reg_mod.get_tool("nonexistent_tool") is None


class TestGetCatalog:
    def test_returns_catalog(self):
        reg_mod.TOOL_REGISTRY.clear()
        reg_mod._agents.clear()
        reg_mod._register_tools()
        from brain.base import BaseAgent

        reg_mod._agents["test"] = BaseAgent("test", "prompt", [], [], is_stub=True)
        catalog = reg_mod.get_catalog()
        assert "agents" in catalog
        assert "tools" in catalog
        assert "test" in catalog["agents"]


class TestListAgents:
    def test_returns_list(self):
        reg_mod._agents.clear()
        from brain.base import BaseAgent

        reg_mod._agents["a"] = BaseAgent("a", "p", [], [], is_stub=True)
        result = reg_mod.list_agents()
        assert len(result) == 1
        assert result[0]["name"] == "a"
        assert result[0]["is_stub"] is True


class TestLoadSkillPrompt:
    def test_missing_returns_default(self):
        result = reg_mod._load_skill_prompt("definitely_not_a_file.md")
        assert "helpful assistant" in result.lower()

    def test_existing_file(self, tmp_path):
        skill_file = tmp_path / "skill.md"
        skill_file.write_text("You are a weather agent.")
        result = reg_mod._load_skill_prompt(str(skill_file))
        assert result == "You are a weather agent."
