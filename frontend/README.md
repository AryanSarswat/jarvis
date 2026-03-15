# JARVIS Frontend

React + Vite + Tailwind dashboard with real-time debug trace viewer and animated JARVIS orb.

## Tech Stack

- **React 19** with TypeScript
- **Vite 6** for dev/build
- **Tailwind CSS** for styling
- **Three.js** / React Three Fiber for the JARVIS orb visualization
- **ESLint** + `typescript-eslint` for linting
- **Vitest** for testing

## Setup

```bash
npm install
npm run dev      # Dev server at http://localhost:5173
npm run build    # Production build to dist/
```

## Scripts

| Command | Description |
|---------|-------------|
| `npm run dev` | Start Vite dev server with HMR |
| `npm run build` | Type-check + Vite production build |
| `npm run preview` | Preview production build |
| `npm run lint` | Run ESLint on `src/` |
| `npm run lint:fix` | Run ESLint with auto-fix |
| `npm run test` | Run Vitest tests |
| `npm run test:watch` | Run Vitest in watch mode |

## Components

| Component | Description |
|-----------|-------------|
| `App.tsx` | Main layout, state management, API calls |
| `JarvisOrb.tsx` | Animated Three.js orb with 4 states (idle, listening, processing, speaking) |
| `InteractionPanel.tsx` | Voice/text input + conversation history |
| `DebugPanel.tsx` | Pipeline trace viewer with expandable steps |
| `TraceStepCard.tsx` | Individual trace step with timing + JSON payloads |

## JARVIS Orb States

- **Idle**: Gentle breathing pulse, slow orbital rings
- **Listening**: Ripple effects, faster pulse, brighter glow
- **Processing**: Amber-tinted rotation, fast spinning rings
- **Speaking**: Audio-reactive pulsing, maximum glow

## Debug Panel

- Pipeline trace timeline for every API call
- Expandable request/response JSON (syntax-highlighted)
- Nested steps for brain internals (planner, orchestrator, agent dispatch, compose)
- Duration waterfall bars with color coding: green (<200ms), amber (<1s), red (>1s)
- Live connection health indicator
