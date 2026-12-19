# Spec: To-do app backend (FastAPI + PostgreSQL)

Hand this file to Antigravity in F2.07, together with your `GEMINI.md`. Ask for a **plan first**.

## Goal
Replace the ready-made F2.05 backend with your own FastAPI backend, so your React to-do app stores its tasks in PostgreSQL.

## Users
One person keeping a personal to-do list (e.g. Anjali in Kochi tracking college tasks). No login yet.

## Data
| Field | Type | Rules |
|---|---|---|
| `id` | int | set by the database |
| `title` | str | required, 1–200 characters, spaces at both ends removed |
| `done` | bool | default `false` |
| `created_at` | datetime | set by the database |

## Endpoints
Keep the same paths your F2.05 frontend already calls. If the ready-made backend used different paths, match those instead and write the change in your README.

| Method | Path | Body | Success | Errors |
|---|---|---|---|---|
| GET | `/todos` | none | 200, list (newest first) | |
| POST | `/todos` | `{"title": "..."}` | **201**, the new todo | 422 bad body |
| GET | `/todos/{id}` | none | 200, the todo | 404 |
| PATCH | `/todos/{id}` | `{"title"?: "...", "done"?: true}` | 200, updated todo | 404, 422 |
| DELETE | `/todos/{id}` | none | **204**, no body | 404 |

## Acceptance criteria
- [ ] `pytest -q` passes with **at least 6 tests**: create (201), list, get one, update, delete (204), 404 on a missing id, 422 on an empty title.
- [ ] Tests do **not** need a real database (swap the repository with `app.dependency_overrides`).
- [ ] All SQL uses `%s` placeholders. No f-strings or `+` to build SQL.
- [ ] `DATABASE_URL` and `FRONTEND_ORIGIN` come from `.env`. No secrets in code.
- [ ] CORS allows only `FRONTEND_ORIGIN`, not `*`.
- [ ] The React app from F2.05 can list, add, complete and delete tasks against this backend.
- [ ] README: how to run it, the endpoints, assumptions. `AI_USE_LOG.md` filled in for every step.

## Out of scope (do NOT build these yet)
- Login and users (optional extra in F2.08 only)
- Deployment (F2.13)
- Due dates, tags, sorting options

## Suggested small steps (one Antigravity request each)
1. Pydantic models: `TodoCreate`, `TodoUpdate`, `Todo`.
2. `schema.sql` + a repository class with `list/create/get/update/delete` using psycopg.
3. The 5 routes, using the repository through `Depends`.
4. An in-memory repository for tests + the 6+ tests.
5. CORS + settings from `.env`.
6. Connect the React app; fix anything that breaks.
