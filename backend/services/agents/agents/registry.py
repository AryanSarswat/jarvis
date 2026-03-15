"""Agent registry — reads config, creates BaseAgent instances."""

from __future__ import annotations

import logging
from pathlib import Path

from jarvis_common.config import get_config

from agents.base import BaseAgent, Tool
from agents.tools import (
    app_control,
    calendar,
    calorie,
    code_exec,
    file_ops,
    finance,
    news,
    obsidian,
    process,
    reminders,
    settings,
    tasks,
    user_profile,
    weather,
    web_search,
)
from agents.tools import (
    common as common_tools_mod,
)

logger = logging.getLogger("agents.registry")

# Map tool function names to their (func, description, parameters) definitions
TOOL_REGISTRY: dict[str, Tool] = {}


def _register_tools():
    """Build the global tool registry from all tool modules."""
    modules = [
        common_tools_mod,
        web_search,
        weather,
        news,
        finance,
        calendar,
        tasks,
        reminders,
        calorie,
        file_ops,
        process,
        settings,
        app_control,
        code_exec,
        obsidian,
        user_profile,
    ]
    for mod in modules:
        if hasattr(mod, "TOOLS"):
            for tool in mod.TOOLS:
                TOOL_REGISTRY[tool.name] = tool


_agents: dict[str, BaseAgent] = {}


def init_registry():
    """Initialize all agents from config."""
    _register_tools()
    config = get_config()
    agent_config = config.get("agents", {})
    registry_config = agent_config.get("registry", {})
    common_tool_names = agent_config.get("common_tools", [])

    # Build common tools list
    common_tools = [TOOL_REGISTRY[name] for name in common_tool_names if name in TOOL_REGISTRY]

    for agent_name, agent_cfg in registry_config.items():
        skill_file = agent_cfg.get("skill", "")
        tool_names = agent_cfg.get("tools", [])
        implemented = agent_cfg.get("implemented", False)

        # Load skill prompt
        skill_prompt = _load_skill_prompt(skill_file)

        # Resolve tools
        agent_tools = [TOOL_REGISTRY[name] for name in tool_names if name in TOOL_REGISTRY]

        is_stub = not implemented or not agent_tools

        agent = BaseAgent(
            name=agent_name,
            skill_prompt=skill_prompt,
            tools=agent_tools,
            common_tools=common_tools,
            is_stub=is_stub,
        )
        _agents[agent_name] = agent
        status = "STUB" if is_stub else "LIVE"
        logger.info(f"Registered agent: {agent_name} [{status}] ({len(agent_tools)} tools)")

    logger.info(f"Total agents registered: {len(_agents)}")


def get_agent(name: str) -> BaseAgent | None:
    return _agents.get(name)


def list_agents() -> list[dict]:
    return [
        {"name": name, "is_stub": agent.is_stub, "tools": [t.name for t in agent.tools]}
        for name, agent in _agents.items()
    ]


def _load_skill_prompt(skill_file: str) -> str:
    """Load a skill .md file, trying /app/ prefix first then relative."""
    for prefix in ["/app/", ""]:
        p = Path(prefix + skill_file)
        if p.exists():
            return p.read_text()
    logger.warning(f"Skill file not found: {skill_file}")
    return "You are a helpful assistant agent."


if __name__ == "__main__":
    init_registry()
    agents = list_agents()
    print(f"Registered {len(agents)} agents:")
    for a in agents:
        status = "STUB" if a["is_stub"] else "LIVE"
        print(f"  {a['name']} [{status}] tools={a['tools']}")
