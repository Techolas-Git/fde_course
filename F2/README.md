# F2 · Web, APIs and AI coding (course files)

Unzip into `~/ai-engineer/` so this folder is `~/ai-engineer/F2`. Set-up steps are in the **F2 Setup Guide (frontend tools)** and the **F2 Setup Guide (backend and AI tools)** in the F2 module folder.

| Folder | What's inside | Unit |
|---|---|---|
| `html-css/lesson` | A semantic page (`01-page.html`); box model + flexbox + one media query (`02-box-and-flex.html`) | F2.01 |
| `html-css/portfolio-v1` | Practice mini-project: portfolio site v1, ready for GitHub Pages | F2.01 |
| `javascript/lesson` | JS basics, arrays and objects (`node 01-basics.js`), the DOM (`03-dom.html`), `fetch` (`04-fetch.js`) | F2.02 |
| `javascript/weather-widget` | Type a city, call Open-Meteo, show the weather (`?offline=1` uses saved samples) | F2.02 |
| `typescript-react/ts-lesson` | TypeScript basics (`npx tsc --noEmit`, `npx tsx types.ts`) | F2.03 |
| `typescript-react/ts-lab` | 6 type errors to fix (`broken.ts`) | F2.03 |
| `typescript-react/recipe-cards` | First React + TS app: recipe cards from typed mock data | F2.03 |
| `react-state/recipe-planner` | Demo step 1: planner form + results page, reading mock JSON | F2.04 |
| `react-state/ai-review` | "AI-generated" shopping list with planted mistakes + `REVIEW-CHECKLIST.md` | F2.04 |
| `react-state/todo-app-starter` | Graded mini-project starter: the to-do app frontend (PR due at the end of F2.08) | F2.04–F2.05 |
| `frontend-backend/backends` | Ready-made FastAPI backends: `todo-backend` (:8000) and `recipe-backend` (:8001). Start each with `./run.sh` | F2.05 |
| `frontend-backend/recipe-planner` | Demo step 2: the planner calling the real backend (`VITE_API_URL`) | F2.05 |
| `frontend-backend/todo-lab` | `api.ts` and `.env.example` for the F2.05 lab (two problems planted) | F2.05 |
| `fastapi` | Hand-written FastAPI app, Pydantic demo, CRUD with status codes, CORS + settings from `.env`, the notes-API lab starter | F2.06 |
| `recipe-planner-api/step1_mock` | Demo step: `/plan` returns mock data for the F2.05 React planner | F2.06 |
| `templates` | `SPEC_TEMPLATE.md`, `CLAUDE.md`, `AI_USE_LOG.md` for AI-coding projects | F2.07 onward |
| `todo-app` | `TODO_SPEC.md` (hand it to Claude Code) and `schema.sql` for the graded to-do backend | F2.07–F2.08 |
| `ai-coding` | A vague request to turn into a spec, the planted-problem AI diff, the Git undo walkthrough | F2.07 |
| `auth` | Password hashing, a sample JWT to decode, the OAuth flow to label | F2.08 |
| `llm` | First LLM call, system prompts, JSON + Pydantic, retry once, cost in ₹ | F2.09 |
| `recipe-planner-api/step2_llm` | Demo step: `/plan` calls a real LLM, validates the JSON, retries once | F2.09 |
| `career-planner-starter` | Optional project: AI Career Planner spec, `CLAUDE.md`, backend models, React frontend shell | F2.09–F2.10 |
| `node/hello-node` | First Node + TypeScript script and the type-error demo | F2.11 |
| `node/express-recipes` | Saved-recipes API in Express + zod (lab reference, 3 tests) | F2.11 |
| `node/compare` | The same route in FastAPI and Express, side by side | F2.11 |
| `networking/tls-lab` | Make a practice CA and certificate, watch a real TLS handshake | F2.12 |
| `networking/exercises` | Starters for K1–K5 | F2.12 |
| `deploy/recipe-planner-server` | nginx config and steps for the live deploy demo (needs a server; optional, not in batch 1) | F2.12 |
| `deploy/todo-backend` | The to-do backend ready for production: settings from env, real `/health`, rate limiter | F2.13 |
| `deploy/todo-frontend-config` | `api.ts` reading `VITE_API_URL` | F2.13 |
| `deploy/scripts` | `check_secrets.sh` (run inside your git repo) | F2.13 |
| `deploy/exercises` | D3 `cors-broken`, D4 startup log to read | F2.13 |
| `career-planner` | AI Career Planner reference: service with retry, mocked tests, `evals/run_evals.py` | F2.14 |
| `demo-day` | `wake_apps.sh`: wake free backends before demos | F2.15 |
| `templates/README_TEMPLATE_v2.md` | README template for the Career Planner and later projects | F2.13 onward |
| `exercises` | Starters for the exercises: HTML/CSS, JS, TS, React, frontend↔backend, AI-assisted (F2.01–F2.05), `backend-ai` (F2.06–F2.10) and `node` (F2.11) | F2.01–F2.11 |
| `interview-prep` | Set 5 (recursion) and SQL Set 2 (F2.01–F2.05); Set 6 and SQL Set 3 (F2.06–F2.10); Set 7 (timed, mixed) and SQL Set 4 (F2.11–F2.15) | homework |

## React projects (any folder with a `package.json`)
```bash
npm install      # once per project; creates node_modules/ (never commit it)
npm run dev      # http://localhost:5173
```
If `npm install` fails on version numbers, make a fresh project with `npm create vite@latest my-app -- --template react-ts` and copy our `src/` (and `public/`) folders into it.

## Backends
```bash
cd frontend-backend/backends/todo-backend
./run.sh                 # first run creates .venv and installs FastAPI (internet needed once)
python3 smoke_test.py    # in a second terminal: checks every endpoint
```

## Python backends from F2.06 (inside WSL or the Mac Terminal)
```bash
cd F2
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # then put your own values in .env
```
Never commit `.env`. It is already in `.gitignore`.

## Node projects from F2.11
```bash
cd node/express-recipes
npm install
npm test          # 3 tests
npm run dev       # http://localhost:3000
```
Needs Node 22 (`node -v`).

## Deploying (F2.13)
Follow the F2 Deployment Guide (Students › Library › F2). Settings and keys go in the host's environment variables, never in the code.
