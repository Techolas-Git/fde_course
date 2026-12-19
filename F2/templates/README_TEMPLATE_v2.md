# <Project name>

<One sentence: what it does and who it is for.>

**Live link:** https://<your-app>.onrender.com
**Demo video (2 min):** <link>
**AI use log:** [AI_USE_LOG.md](AI_USE_LOG.md)

## The problem
<2–3 sentences in plain words. Who has this problem? What do they do today?>

## How to run it locally
```bash
# backend
cd backend && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then fill in your own values
uvicorn app.main:app --reload
# frontend
cd frontend && npm install && npm run dev
```

## Environment variables
| Name | What it is | Example (not real) |
|---|---|---|
| DATABASE_URL | PostgreSQL connection string | postgresql://user:pass@host/db?sslmode=require |
| FRONTEND_ORIGIN | The frontend URL allowed by CORS | https://<your-app>.onrender.com |
| LLM_API_KEY | LLM key (backend only, spending cap set) | — |

## Assumptions and limits
- <e.g. "Plans are suggestions, not career advice from a counsellor.">
- <e.g. "The free backend sleeps after 15 minutes; the first request can take about a minute.">
- <e.g. "English only.">

## Evals
| Test input | Automatic checks | Makes sense? | Notes |
|---|---|---|---|
| <profile 1> | PASS PASS PASS PASS | Yes | |
| <profile 2> | PASS PASS FAIL PASS | Partly | Roadmap stopped at day 60 |

<x>/5 passed every automatic check. How you ran them: `python evals/run_evals.py --url <live link>`

## What I'd do next
- <1–3 honest next steps>
