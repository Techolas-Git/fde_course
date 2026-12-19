# Capstone starter: the walking skeleton (M9.06)

Copy this folder into your team's repo (with `shared/` and your case under `cases/`), set `CASE` to your partner's
slug, and make it pass `check_skeleton.py` in sprint 1. Then grow the insides; keep the shape.

```
CASE=retail python3 capstone_starter/check_skeleton.py       # sprint 1 checklist: PASS/TODO
CASE=retail python3 capstone_starter/evals/run_evals.py      # the eval gate CI runs on every PR
CASE=retail uvicorn app.main:app --port 8000                 # from capstone_starter/
docker build -f capstone_starter/Dockerfile -t capstone:0.1.0 .   # from the M9 folder
```

| Layer | File | Sprint |
|---|---|---|
| Web app (/health, /ready, /ask) | app/main.py | 1 (sign-in and rate limits from M8.05 before user testing) |
| Graph: intake -> agent_one -> guard | app/platform.py | 1 shape; agents in 2-3 |
| Partner's system through MCP | app/mcp_link.py | 1 |
| Tracing with PII masked | shared/tracing, shared/pii | 1 |
| Eval gate + CI | evals/, .github/workflows/ci.yml | 1; golden set grows in 4 |
| Container | Dockerfile | 1 |
