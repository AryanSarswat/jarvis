# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Venv (uv-managed)
source .venv/bin/activate
uv sync                          # Install/update all deps
uv add <package>                 # Add a dependency

# Testing
uv sync --extra dev                        # Install test deps
pytest                                     # Run all tests
pytest --cov --cov-report=term-missing     # Run with coverage
pytest tests/test_gateway/                 # Run gateway tests only
pytest tests/test_brain/tools/             # Run tool tests only
pytest -x                                  # Stop on first failure

# Linting
ruff check .                     # Lint (E/F/I/W rules, line-length 120)
ruff check --fix .               # Auto-fix lint issues
ruff format .                    # Format all files
ruff format --check .            # Check formatting without changing

# Docker
docker compose up -d             # Start backend services only
docker compose logs -f <service> # Tail one service

# CLI REPL (requires gateway running)
python main.py                   # Text or voice mode against localhost:8000
```

## Architecture

Five FastAPI microservices, each in `services/<name>/`:

| Service | Port | Role |
|---------|------|------|
| gateway | 8000 | Pipeline orchestrator, entry point |
| auth | 8001 | User verification |
| perception | 8002 | STT (Whisper) + TTS (Piper) |
| brain | 8003 | RAG -> DAG Planner -> Orchestrator -> Verifier -> Renderer + all agents/tools |
| output_composer | 8005 | Response formatting + TTS delivery |

### Shared package: `jarvis_common/`

Installed into each Docker image via `pip install /app/jarvis_common/`. Contains:
- `models.py` — All Pydantic contracts (`CommonRequestEnvelope`, `BrainInput`, `ExecutionDAG`, `NodeResult`, `TraceStep`, etc.)
- `config.py` — Loads `config.yaml`, provides `get_service_url(service)` (Docker vs local)
- `llm_client.py` — OpenAI-compatible async client wrapping LM Studio

### Request flow (gateway/pipeline.py)

1. Normalize input -> `CommonRequestEnvelope`
2. Auth + STT (parallel via `asyncio.gather`)
3. Brain: RAG selects tools/agents -> Planner produces `ExecutionDAG` -> Orchestrator executes DAG (topological sort + parallel dispatch) -> Verifier checks satisfaction (retry up to 3x) -> Renderer composes JARVIS-voice response
4. Output Composer: optional TTS
5. Return `PipelineResponse` with nested `TraceStep` hierarchy

### Brain pipeline (services/brain/brain/)

- `rag.py` — RAG subagent: selects relevant tools/agents from catalog via LLM
- `planner.py` — Produces `ExecutionDAG` with typed nodes using RAG-selected tools only
- `orchestrator.py` — Deterministic DAG scheduler: topological sort + `asyncio.gather` for parallel dispatch. Zero LLM calls.
- `agent_executor.py` — Local dispatch: executes `tool_call` and `subagent` nodes in-process via `BaseAgent`
- `verifier.py` — Post-execution verification: checks if results satisfy user request, can re-plan
- `renderer.py` — Aggregates results with JARVIS personality via LLM
- `registry.py` — Reads `config.yaml`, creates `BaseAgent` instances with resolved `Tool` objects
- `base.py` — `BaseAgent._run_tool_loop()`: LLM tool-use loop (send tools schema -> LLM picks tools -> execute -> feed back -> repeat, max 5 iterations)

### Agent/tool system

- `config.yaml` -> `agents.registry` maps each skill to its tools and skill prompt `.md` file
- Each `Tool` subclass lives in `services/brain/brain/tools/`, exports `TOOLS` list
- `registry.py` reads config, creates `BaseAgent` instances with resolved `Tool` objects

### Adding a new tool

1. Create `Tool` subclass in `services/brain/brain/tools/<module>.py` with `name`, `description`, `parameters`, `execute()`
2. Export `TOOLS = [MyTool()]`
3. Import module in `brain/registry.py`
4. Add tool names to the agent's entry in `config.yaml` under `agents.registry.<skill>.tools`

### Brain prompts

Externalized as `.md` templates in `services/brain/brain/prompts/`:
- `rag.md` — RAG subagent system prompt (`{tool_catalog}`, `{agent_catalog}`)
- `planner.md` — DAG planner prompt (`{selected_tools}`, `{selected_agents}`)
- `verifier.md` — Verification prompt (`{user_text}`, `{plan_summary}`, `{results_summary}`)
- `renderer.md` — JARVIS personality + aggregation (`{user_text}`, `{results}`)

Loaded at import time by `prompts.py`. Module-level constants (`RAG_SYSTEM_PROMPT`, `PLANNER_SYSTEM_PROMPT`, `VERIFIER_PROMPT`, `RENDERER_PROMPT`) are the public API.

## Config

`config.yaml` is the central configuration:
- `services.<name>.port` — Service ports
- `services.brain.max_verify_retries` — Max verification retries (default 3)
- `personality.tts_params` — Voice settings per personality
- `agents.common_tools` — Tools available to all agents (currently: `get_current_time`, `get_user_profile`)
- `agents.registry.<skill>` — Skill prompt file, tool names, `implemented` flag

Environment: `.env` at project root (LLM_BASE_URL, API keys). Loaded by `python-dotenv`.
