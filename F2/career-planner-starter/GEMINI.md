# Project context: AI Career Planner

## What this is
A small full-stack app: React + TypeScript frontend (Vite) and a FastAPI backend that calls an LLM.
Users are freshers in Kerala. Output is a planning aid, never a promise of a job or salary.

## Stack and commands
- Backend (`backend/`): Python 3.12, FastAPI, Pydantic v2, pytest. Run `uvicorn main:app --reload`. Test `pytest -q`.
- Frontend (`frontend/`): React 18 + TypeScript + Vite. Run `npm run dev`. Backend URL in `VITE_API_URL`.
- LLM: Gemini API via the `google-genai` Python SDK (free key from Google AI Studio). Model and key come from `.env` (`LLM_MODEL`, `GEMINI_API_KEY`).

## Rules for the AI tool
1. Plan first, then one small step at a time. Tell me which files you will touch.
2. Never call the LLM from the frontend. Never put keys in code or in prompts.
3. Always set `max_output_tokens` (and keep `thinking_level` low). Retry an invalid model reply once only.
4. Validate every model reply with the Pydantic models in `backend/models.py`.
5. Tests must mock the LLM. Never delete or weaken a test.
6. Only use packages already in requirements.txt / package.json; ask before adding one.
7. Run the tests after every change and show me the result.
