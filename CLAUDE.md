# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

JARVIS (Just A Rather Very Intelligent System) — a local, privacy-first AI assistant. Microservices backend (Python/FastAPI) + React frontend with real-time debug dashboard. Uses LM Studio for local LLM inference.

## Common Commands

```bash
# Docker (from root)
make build          # Build all containers
make up             # Start all services
make down           # Stop everything
make logs           # Tail all logs
make health         # Check all service health endpoints
make clean          # Nuke containers, volumes, images
make dev            # Backend in Docker + frontend dev server (localhost:5173)

# Linting
cd frontend && npm run lint                    # ESLint
cd backend && ruff check . && ruff format .    # Ruff (lint + format)

# Pre-commit (runs ruff + eslint on staged files)
pre-commit install
pre-commit run --all-files

# Backend venv (uv-managed, Python 3.12+)
cd backend && source .venv/bin/activate
uv sync                                        # Install/update deps

# Frontend
cd frontend && npm install && npm run dev      # Dev server
cd frontend && npm run build                   # Production build
```

## Architecture

5 backend microservices communicating over HTTP, orchestrated by a gateway:

```
Client → Gateway(:8000) → Auth(:8001)
                        → Perception(:8002)  [STT/TTS]
                        → Brain(:8003)       [RAG → DAG Planner → Orchestrator → Verifier → Renderer + all agents/tools]
                        → Output Composer(:8005) [Response + TTS]
```

**Request pipeline** (`gateway/pipeline.py`): Normalize → Auth (parallel with STT if audio) → Brain (RAG select → plan DAG → execute DAG → verify → render) → Output Composer → Response with full trace data.

**Service discovery**: `jarvis_common.config.get_service_url()` returns `http://<service>:<port>` in Docker (`DOCKER_ENV=1`) or `http://localhost:<port>` locally.

## Key Conventions

- **All data contracts** live in `backend/jarvis_common/jarvis_common/models.py` (Pydantic v2). Every inter-service call uses these models.
- **Agent registry** is config-driven via `backend/config.yaml` — maps skill names to tool lists and skill prompt files.
- **Tool pattern**: Each tool is a `Tool` subclass in `backend/services/brain/brain/tools/` with a `name`, `description`, `parameters` (OpenAI function schema), and `execute(**kwargs)` method. Tools export a `TOOLS` list.
- **Brain prompts** are `.md` templates in `backend/services/brain/brain/prompts/`, loaded by `prompts.py`. Constants: `RAG_SYSTEM_PROMPT`, `PLANNER_SYSTEM_PROMPT`, `VERIFIER_PROMPT`, `RENDERER_PROMPT`.
- **Trace data** flows through the entire pipeline — every step records timing, request/response summaries, and nested children in `TraceStep` objects.
- **Ruff config**: line-length 120, Python 3.12, rules E/F/I/W (see `backend/pyproject.toml`).
- **ESLint config**: flat config with `@eslint/js` + `typescript-eslint` (see `frontend/eslint.config.js`).

## Project Layout

```
├── docker-compose.yml          # All services + frontend
├── Makefile                    # Top-level commands
├── backend/
│   ├── config.yaml             # Service ports, agent registry, personalities
│   ├── pyproject.toml          # Deps + ruff config (uv-managed)
│   ├── jarvis_common/          # Shared package: models, config, LLM client
│   ├── services/{gateway,auth,perception,brain,output_composer}/
│   └── main.py                 # CLI REPL client
└── frontend/
    ├── src/App.tsx              # Main layout + state
    ├── src/api.ts               # Gateway API client
    └── src/components/          # JarvisOrb, InteractionPanel, DebugPanel
```
