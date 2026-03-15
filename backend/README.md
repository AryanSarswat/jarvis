# JARVIS Backend

Microservices architecture powered by FastAPI, with LLM-driven agent orchestration.

## Architecture

| Service | Port | Responsibility |
|---------|------|----------------|
| Gateway | 8000 | Entry point, pipeline orchestration, CORS |
| Auth | 8001 | User verification |
| Perception | 8002 | STT (Whisper) & TTS (Piper) |
| Brain | 8003 | Planner + Orchestrator (ReAct loop) |
| Agents | 8004 | 31 skill agents with LLM tool-use |
| Output Composer | 8005 | Response formatting + TTS delivery |

Shared code lives in `jarvis_common/` (models, config, LLM client).

## Setup

```bash
# Start all services via Docker
docker compose up -d

# Or from project root
make up
```

## Linting

```bash
# Lint check
ruff check .

# Format check
ruff format --check .

# Auto-fix
ruff check --fix . && ruff format .
```

Configuration is in `pyproject.toml` (ruff line-length=120, Python 3.12).

## Agent System

Each agent is a `BaseAgent` with a skill prompt + curated `Tool` subclasses. The tool loop:

1. LLM receives system prompt + user action
2. LLM may request tool calls
3. Tools execute via `tool.execute(**args)`
4. Results fed back to LLM
5. Repeat until LLM gives a direct answer (max 5 iterations)

### Adding a New Tool

Create a `Tool` subclass in `services/agents/agents/tools/`:

```python
from agents.base import Tool

class MyTool(Tool):
    name = "my_tool"
    description = "What it does"
    parameters = {
        "type": "object",
        "properties": {"arg": {"type": "string", "description": "..."}},
        "required": ["arg"],
    }

    def execute(self, arg: str, **kwargs) -> dict:
        return {"result": "..."}

TOOLS = [MyTool()]
```

Then register the tool names in `config.yaml` under the appropriate agent.

### Prompt Templates

Brain prompts are externalized as `.md` files in `services/brain/brain/prompts/`:
- `skill_list.md` — Available skills
- `planner.md` — Planner system prompt (uses `{skill_list}` placeholder)
- `orchestrator.md` — Orchestrator eval prompt
- `composer.md` — Response composition prompt

Loaded at import time by `prompts.py` — existing imports remain unchanged.

## CLI REPL

```bash
python main.py
```

Interactive text-based client that talks to the gateway.
