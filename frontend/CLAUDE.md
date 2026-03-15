# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
npm install              # Install dependencies
npm run dev              # Vite dev server at localhost:5173 (proxies /api → gateway:8000)
npm run build            # TypeScript type-check + Vite production build → dist/
npm run preview          # Preview production build
npm run lint             # ESLint on src/
npm run lint:fix         # ESLint with auto-fix
npm run test             # Vitest run
npm run test:watch       # Vitest watch mode
```

## Stack

React 19, TypeScript (strict), Vite 6, Tailwind CSS, Three.js (via React Three Fiber/Drei).

## Architecture

Single-page app with two panels: interaction (left) and debug trace viewer (right).

### API layer (`src/api.ts`)

Talks directly to `http://localhost:8000` (gateway). Two main endpoints:
- `POST /process/text` — `{ text, source_node_id }` → `PipelineResponse`
- `POST /process/audio` — FormData with WAV blob → `PipelineResponse`

In dev mode, Vite proxies `/api` → `http://localhost:8000` (rewriting the prefix), but `api.ts` currently uses direct URLs.

### State (`src/App.tsx`)

- `jarvisState`: `'idle' | 'listening' | 'processing' | 'speaking'` — drives orb animation
- `conversation`: array of `ConversationEntry` — each has `userInput`, `response`, `trace`
- `selectedId`: which conversation entry's trace to show in debug panel

### Components

- **JarvisOrb** — Three.js animated sphere with 4 visual states. Uses `useFrame` for per-frame animation. Audio-reactive in speaking state via `src/lib/audioAnalyser.ts`.
- **InteractionPanel** — Voice recording (MediaRecorder API → WAV), text input, conversation history sidebar.
- **DebugPanel** — Renders nested `TraceStep` tree from pipeline response. Each step shows endpoint, timing bar, expandable request/response JSON.
- **TraceStepCard** — Recursive component for trace steps. Color-coded timing: green (<200ms), amber (<1s), red (>1s).

### Types (`src/types.ts`)

Mirrors backend's `TraceStep` and `PipelineResponse` models. Keep in sync with `jarvis_common/models.py`.
