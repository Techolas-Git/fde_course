# Spec: AI Career Planner (optional student project, F2.09–F2.15)

## Goal
A fresher enters their education, skills, interests and goal. The app returns realistic target roles, the skill gaps for each, and a 90-day learning roadmap. It is a **planning aid, not career advice** and must say so on screen.

## Users
Final-year students and recent graduates in Kerala (for example Arjun, a BCA graduate from Thrissur). Most are not technical about AI. The F2.15 demo is for a **non-technical audience**.

## Inputs (`POST /career-plan`)
| Field | Type | Rules |
|---|---|---|
| `education` | str | 2–200 chars, e.g. "BCA, 2025, Calicut University" |
| `skills` | list[str] | 1–20 items |
| `interests` | list[str] | 0–10 items |
| `goal` | str | 5–300 chars, e.g. "a first job in data or AI within 6 months" |

## Output
| Field | Type | Rules |
|---|---|---|
| `target_roles` | list of `{title, why_it_fits}` | 2–4 roles |
| `skill_gaps` | list of `{skill, priority}` | priority is one of `high`, `medium`, `low` |
| `roadmap` | list of `{weeks, focus, tasks}` | covers 90 days in 3–6 blocks, e.g. "Weeks 1–2" |
| `disclaimer` | str | always present |

## Acceptance criteria
- [ ] The backend validates the request (422 on bad input) and validates the model's JSON with Pydantic.
- [ ] An invalid model reply is retried once; then the API returns 502 with a friendly message.
- [ ] `max_output_tokens` is set. The API key is only in the backend `.env`.
- [ ] Backend tests pass with the LLM call mocked (no real calls in tests).
- [ ] The React form shows a loading state, the plan, and a readable error.
- [ ] The app never promises a job or a salary. Roles are suggestions.
- [ ] README with assumptions + AI_USE_LOG.md kept up to date.

## Out of scope for now
Login and saved plans (optional extra), deployment (F2.13), job listings, salary figures.
