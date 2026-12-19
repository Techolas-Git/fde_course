# Project context for Antigravity / Gemini Code Assist

## What this project is
<one paragraph: the app, who uses it, what it does>

## Stack
- Backend: Python 3.12, FastAPI, Pydantic v2, psycopg 3, pytest
- Frontend: React + TypeScript (Vite), from F2.01–F2.05
- Database: PostgreSQL

## How to run
- Backend: `uvicorn app.main:app --reload` (from `backend/`)
- Tests: `pytest -q`
- Frontend: `npm run dev` (from `frontend/`)

## Rules for the AI tool
1. Make one small change at a time. Show me a plan before writing code.
2. Never delete, skip or weaken a test to make it pass. If a test fails, tell me why.
3. Never put secrets in code. Read them from environment variables (`.env`).
4. Use parameterised SQL (`%s` placeholders). Never build SQL with f-strings.
5. Only use packages listed in `requirements.txt` / `package.json`. Ask before adding one.
6. Only touch the files I name. Ask before changing anything else.
7. After each change: run `pytest -q` and show me the result.

## Folder map
<list the main folders and what lives in each>
