# J.A.R.V.I.S

**Just A Rather Very Intelligent System** — A local, privacy-first AI assistant with a microservices backend and a real-time debug dashboard.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (:3000)                     │
│   ┌─────────────────────┬─────────────────────────────┐     │
│   │  Interaction Panel  │      Debug Panel             │     │
│   │  ● Voice recording  │  ● Pipeline trace timeline   │     │
│   │  ● Text input       │  ● Expandable step details   │     │
│   │  ● JARVIS orb viz   │  ● Request/response JSON     │     │
│   │  ● Conversation     │  ● Timing waterfall bars     │     │
│   └─────────────────────┴─────────────────────────────┘     │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                     Gateway (:8000)                          │
│  /process/text  /process/audio  /health                      │
│  Orchestrates pipeline, CORS enabled, returns trace data     │
└──┬────────┬────────────┬──────────────────┬─────────────────┘
   │        │            │                  │
   ▼        ▼            ▼                  ▼
┌──────┐ ┌──────────┐ ┌──────────────┐ ┌──────────────────┐
│ Auth │ │Perception│ │    Brain     │ │ Output Composer  │
│:8001 │ │  :8002   │ │   :8003     │ │     :8005        │
│      │ │ STT/TTS  │ │Planner +    │ │ Text + TTS       │
│Verify│ │ Whisper  │ │Orchestrator │ │ delivery         │
│user  │ │ Piper    │ │ ReAct loop  │ │                  │
└──────┘ └──────────┘ └──────┬──────┘ └──────────────────┘
                             │
                      ┌──────▼──────┐
                      │   Agents    │
                      │   :8004     │
                      │ 31 skills   │
                      │ LLM tools   │
                      └─────────────┘
```

## Quick Start

### Prerequisites

- Docker & Docker Compose
- [LM Studio](https://lmstudio.ai/) running on `localhost:1234` with a model loaded
- Node.js 20+ (for frontend dev mode only)

### 1. Configure environment

```bash
cp .env.example .env
# Edit .env with your API keys
```

### 2. Start everything

```bash
make build   # Build all containers
make up      # Start all services + frontend
make health  # Check service health
```

- **Frontend**: http://localhost:3000
- **Gateway API**: http://localhost:8000

### 3. Development mode

```bash
make dev     # Backend in Docker + frontend dev server (http://localhost:5173)
```

## Commands

```bash
make build     # Build all Docker images
make up        # Start all services
make down      # Stop all services
make logs      # Tail all service logs
make health    # Check all service health
make clean     # Remove containers, volumes, images
make dev       # Backend in Docker + frontend dev server
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/process/text` | Process text input |
| POST | `/process/audio` | Process audio file |
| POST | `/process` | Process full envelope |
| GET | `/health` | Gateway health check |

## Available Agents

**Live**: web_search, weather, news, finance, calendar, tasks, reminders, calorie_tracker, file_ops, process_monitor, settings, app_control, code_execution, obsidian_knowledge, user_profile

**Stub**: events, traffic, geolocation, email, phone_call, gym_logger, vitals, lighting, tv_control, media_spotify, ir_device, presence, ssh, image_analysis, face_recognition, video_processing

## Development

### Linting & Pre-commit

```bash
# Install pre-commit hooks
pip install pre-commit
pre-commit install

# Manual lint
cd frontend && npm run lint
cd backend && ruff check . && ruff format --check .
```

### CI

GitHub Actions runs lint + type-check + build on every push/PR to `main`. See `.github/workflows/ci.yml`.

## Docs

- [Frontend docs](frontend/README.md)
- [Backend docs](backend/README.md)
