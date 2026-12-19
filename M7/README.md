# M7 Agents, MCP and voice: course files

Unzip to `~/ai-engineer/M7` and run everything from that folder. Python 3.10+. Everything runs **offline with no key**:
the "model" is a course stand-in that follows simple rules (search, read the best pages, answer with citations), and
`agentkit/lg.py` has LangGraph's shape. With keys and packages, the same code runs on real models and real LangGraph
(see "Real frameworks" below).

| Folder | Unit | What's in it |
|---|---|---|
| `agentkit/` | all | the small course library: `search` (offline course web pages), `tools`, `model` (stand-in + real adapters), `lg` (StateGraph, MemorySaver, PgSaver, interrupt, Command), `prebuilt` (create_agent), `crew` (CrewAI's shape), `jobtools` (job-board tools) |
| `data/corpus/pages.json` | M7.01 | 16 course-made web pages. Real place names, **made-up figures**: never quote them as facts |
| `agent_loop/` | M7.01 | `from_scratch.py` (an agent in about 40 lines of code), `guards.py` (3 failures and their guards, a rupee budget) |
| `graphs/` | M7.01–M7.02 | `researcher_graph.py` (search → read loop → write, a conditional edge, a reducer), `react_vs_custom.py` |
| `research_team/` | M7.01 preview, M7.05–M7.06 | the instructor demo team: `team.py`; `patterns.py` (one vs a team, sequential, supervisor, parallel, critic loop), `langgraph_team.py` (the team as one graph), `crewai_team.py`, `compare_frameworks.py` |
| `mcp_servers/` | M7.07 | `search_server.py` (a real MCP server: 2 tools, a resource, a prompt), `try_search_server.py` (a client), `agent_with_mcp.py`, `mcp_config.example.json` + `USE_IN_ANTIGRAVITY.md` (connect them to Antigravity); `sheets_server/` = the **graded mini** starter, `check_server.py`, `backends.py` (local copy or real Google Sheets) |
| `data/sheets/` | M7.07–M7.12 | the course spreadsheets (Kayal Spices sales; staff pay is out of scope). `python3 tools/make_sheet_data.py` resets them |
| `approval/` | M7.08 | `interrupt_resume.py` (the brief waits for a person), `approval_queue.py` (policy, timeout = no action, the log), `web_page.py`, `slack_buttons.py` |
| `permissions/` | M7.08 | `least_privilege.py` (tools per agent), `limits.py` (3 a day per client), `audit.py` (a log you can't quietly edit), `injection_tests.py` (a job ad with hidden instructions) |
| `jobhunt/` | M7.14 on | the graded project's sprint 1 starter: `finder.py`, `writer.py`, `supervisor.py` (TODOs), `fact_check.py` (done), `check_sprint1.py`. M7.15 adds files from a change pack your trainer hands out in class |
| `jobhunt/evals/` | M7.17 | your job-hunt eval suite: `scenarios.json` (8 examples: grow it to 20+), `checks.py`, `run_evals.py` (`--save`, `--compare` shows regressions; prints the success metric). `data/eval/relevance.json`: the course coach's labels |
| `browser/` | M7.13 (optional) | `apply_via_page.py`: Playwright submits an **already approved** application on the course job board's web page (`/board`), with screenshots in `browser/evidence/`. Needs `pip install playwright && playwright install chromium` |
| `voice/` | M7.10, M7.21 | `pipeline.py` (a voice turn stage by stage, streaming vs waiting, the 1-second budget), `turns.py` (end of speech, barge-in), `wer.py` + `stt_compare.py` (how well speech-to-text hears English, Malayalam, Manglish), `consent.py`, `phone.py` (Rs per minute on a phone line), `services.py` (stand-ins; `VOICE_SERVICE=sarvam` for the real service), `booking.py`, `server.py` + `web/index.html` (the voice bot in the browser with a delay log) |
| `data/voice/` | M7.10, M7.21 | the course voice set: 10 scripts with transcripts (record the audio with consent into `data/voice/audio/`). The stand-in's "heard" text is written by the course team, **not** measured |
| `practice/voice_bot/` | M7.21 | practice: the booking assistant's voice front-end, 5 TODOs and `--check` |
| `reliability/` | M7.11 | `limits.py` (steps, tokens, Rs per run, Rs per user per day), `timeouts.py` (every call AND the whole run), `retry.py`, `circuit_breaker.py`, `degrade.py`, `flaky.py` (break search on purpose), `reliable_agent.py` (all of it around the M7.01 loop, with a trace) |
| `agent_evals/` | M7.11 | `scenarios.json` (outcome, path and safety scenarios), `runner.py` (`--faulty` shows the path catching what the outcome misses), `trace_view.py`, `judge.py` (LLM-as-judge with the swap test) |
| `memory/` | M7.02 | `short_term.py` (threads, summarising), `long_term.py` (PostgreSQL, never-store rules, see + delete), `checkpoints.py` (crash, resume, replay) |
| `sdks/` | M7.03 | the researcher in the Claude Agent SDK and the OpenAI Agents SDK; `compare.py` |
| `job_board/`, `data/jobs.json`, `data/resumes/` | M7.03 on | the **course job board** API (search, apply only with an approval id, 5 a day). All companies and people are invented |
| `practice/web_search_agent/` | M7.01–M7.02, M7.21 | practice mini-project starter with 6 TODOs and `--check` |
| `templates/` | M7.04, M7.09, M7.11, M7.15 | `RISK_APPROVAL_REGISTER.md`, `STATUS_UPDATE.md`, `DONE_MEANS.md` (M7.16), `AGENT_EVAL_SCENARIO.md`, `RELIABILITY_CHECKLIST.md`, `CHANGE_IMPACT_NOTE.md` |
| `exercises/m7_01_09_starter.py` | M7.01–M7.04, M7.09 | code exercises E1–E5 with self-checks |
| `exercises/m7_05_08_starter.py` | M7.05–M7.08 | code exercises E6–E11 with self-checks |
| `exercises/m7_10_15_starter.py` | M7.10–M7.15 | code exercises E12–E17 with self-checks |
| `tests/` | | `python3 -m pytest -q tests` (37 tests) |

`./run_all.sh` runs every demo in order. PostgreSQL is needed for `memory/long_term.py` and `memory/checkpoints.py`
(set `DATABASE_URL`, for example `postgresql://me@localhost/me`).

## Real frameworks (trainer dry run; checked 17 Dec 2026)
- `AGENT_MODEL=claude` (with `ANTHROPIC_API_KEY`) or `AGENT_MODEL=openai` (with `OPENAI_API_KEY`): the same agent loop on a real model. Set a spending cap on the key first.
- `USE_LANGGRAPH=1` after `pip install langgraph` (1.3.4): `agentkit/lg.py` re-exports the real StateGraph. LangGraph v1 deprecated `create_react_agent`; use `from langchain.agents import create_agent`.
- `pip install claude-agent-sdk` (0.2.198) / `pip install openai-agents` (0.26.0) for `sdks/`.
- `USE_CREWAI=1` after `pip install crewai` (1.x; Python 3.10-3.13): `agentkit/crew.py` re-exports the real Agent, Task, Crew, Process.
- MCP: the `mcp` package (2.x; 2.3.0 here, spec 2026-07-28) runs for real. In 2.x `FastMCP` is called `MCPServer`
  (`from mcp.server.mcpserver import MCPServer`). MCP Inspector needs Node.js 22+: `npx @modelcontextprotocol/inspector python3 mcp_servers/search_server.py`.
- `SHEETS_BACKEND=google` with a service-account key for the real Google Sheets (see `mcp_servers/sheets_server/backends.py`).
- Slack approval buttons: the course Slack app from M5.07 (`SLACK_BOT_TOKEN`, `SLACK_SIGNING_SECRET`).
- Voice: `VOICE_SERVICE=sarvam` with `SARVAM_API_KEY` (capped). Chosen 17 Dec 2026 for Malayalam and code-mixed speech, billing in rupees and streaming: speech-to-text Rs 0.49 a minute (REST: up to 30 s per request), text-to-speech Bulbul v4 Flash Rs 2.00 per 1,000 characters. Model names (`SARVAM_STT_MODEL`, default `saaras:v3`; `SARVAM_TTS_MODEL`, default `bulbul:v3`) change often: check the docs. Second option: Google Cloud Speech-to-Text (ml-IN), US$0.016 a minute. The browser page needs `localhost` (or HTTPS) for the microphone.

## Rules
- Agents here only search the course pages and the course job board. Never point them at real job sites.
- Nothing is applied, sent or published without a person's yes. No answer means no action.
- The Sheets server reaches ONE spreadsheet. Never share a service account with more than the course sheet; never commit its key.
- Never store phone numbers, emails, addresses, ID numbers or health details in memory (`memory/long_term.py` refuses them).
- `.env` is never committed.
- Voice: nothing is recorded before a clear yes (`voice/consent.py`). Labs use the course voice set, never callers' audio.
