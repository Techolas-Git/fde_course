# M4: LLM apps, open models and client discovery — course files (M4.01–M4.20)

Instructor demo: the **Nila Kart support assistant** (a made-up online store in Kochi). Graded project: the **booking assistant**
(discovery call M4.09, scoping doc M4.10, build sprints M4.12 and M4.14, finish and deploy M4.18, demo day M4.19–M4.20). Graded mini-project: the **data analyst agent** (M4.11–M4.15). Put this folder in `~/ai-engineer/M4`.

## Setup
```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                 # add your free Gemini key (AI Studio, billing off), or use ollama
python3 -m pytest -q                 # 98 tests + 1 expected failure (Exercise I3), no key, no internet (3 booking tests skip until you set up the databases below)
```
No key yet? `LLM_PROVIDER=fake` is an offline stand-in (free, not a real model). From M4.06, `LLM_PROVIDER=replay` plays back
**recorded sample replies** written by the course team for the course prompts: the scripts run, but the numbers are not real model results.

**Ollama** (M4.08–M4.09, M4.13): install from ollama.com/download, then **before M4.08** `ollama pull qwen3:4b` (about 2.5 GB);
**before M4.13** also `ollama pull llama3.2:3b` (about 2 GB) for the router lab.

## Databases for M4.11 onward (made-up data, your own PostgreSQL)
Run once from this folder (Linux/WSL: `sudo -u postgres psql ...`; Mac: `psql -d postgres ...`):
```
sudo -u postgres psql -f data_agent/setup_kayal.sql
sudo -u postgres psql -d kayal -f data_agent/readonly_user.sql
sudo -u postgres psql -f support_assistant/orders_setup.sql
sudo -u postgres psql -f multimodal/receipts_setup.sql
sudo -u postgres psql -f booking_assistant/example_schema.sql
```
No psycopg? `coursedb.py` falls back to the `psql` program. From M4.11 the demos run offline with a **scripted stand-in**
(fixed rules, not a real model, ₹0); add `--provider claude` (or openai, gemini) to run the same code on a real model.

## What's here
| Folder | Units | What |
|---|---|---|
| `llm/` | M4.02 onward | `LLMClient` + `ClaudeClient`, `OpenAIClient`, `GeminiClient`, `FakeClient`; errors; `with_retries`; `pricing.py` (₹, prices checked 15 Dec 2026). M4.07 adds `chat_json` (native structured outputs); M4.08 adds `ollama.py`; `replay.py` plays recorded samples |
| `llm_basics/` | M4.01 | five failing prompts worksheet, `tokens_are_money.py` |
| `apis/` | M4.02 | `raw_calls.py`, `one_prompt_all.py`, `backoff_demo.py`, `timeout_demo.py`, `stream_terminal.py` |
| `choosing_models/` | M4.03 | `cost_calculator.py`, `latency.py`, `count_tokens.py`, `evals/` (20-question eval set + runner), `enterprise_examples.py` |
| `chat_memory/` | M4.04 | `memory_demo.py`, `history_growth.py` |
| `support_assistant/` | M4.02 onward | the demo: `server.py` (FastAPI, NDJSON streaming), `core.py`, `memory.py`, `policy.py`, `cost_log.py`, `web/`; M4.06 adds `prompting.py` (template) and `context.py` (order + budget + no private data); M4.07 adds triage before the reply |
| `chatbot_memory_starter/` | M4.04–M4.05 | practice mini-project starter |
| `model_choice_lab/` | M4.05 | 10 booking messages and `run_lab.py` |
| `prompts/` | M4.06–M4.07 | prompt **templates** as files (`support_system` v1–v3, `booking_extract`, `intent_classify`, `my_support`), each with a CHANGELOG; `loader.py` refuses missing placeholders |
| `prompting/` | M4.06 | `prompt_anatomy.py` (the 6 parts), `context_demo.py` (the context window as a budget) |
| `evals/` | M4.06 | `run_prompt_eval.py`: every version of a prompt on the 20-question eval set |
| `structured/` | M4.07 | `schemas.py` (Pydantic `Booking`, `Triage`), `extract.py` (parse → validate → 1 retry → clear failure), `dates.py` (IST), `tasks.py` |
| `structured_demos/` | M4.07 | `native_requests.py`, `booking_lab.py` (15 messages, scored), `intent_demo.py` (+ confusion matrix), `fail_cleanly.py`, `support_with_triage.py` |
| `open_models/` | M4.08 | `ollama_check.py`, `compare_hosted_vs_local.py` |
| `ollama_lab/` | M4.09 | practice mini-project: run a model locally (brief, runner, recommendation template) |
| `discovery/` | M4.07–M4.10 | call prep sheet, practice brief, same-day summary template, scoping doc template + checklist |
| `data/` | M4.07 | `booking_messages_15.jsonl` (with expected answers), `support_intents.jsonl` (20, labelled) |
| `exercises/` | M4.06–M4.09 | starters (see `exercises/README.md`) |
| `recordings/`, `tools/` | – | recorded SAMPLE replies; `mock_ollama.py` (tests only, NOT a model), `make_sample_recordings.py` |
| `booking_assistant/` | M4.05 onward | the graded project overview; from M4.12 `SPRINT_CHECKLIST.md`, an EXAMPLE schema + two tools + tests (adapt them to YOUR scoping doc) |
| `llm/` (tools) | M4.11–M4.13 | `tools.py` (one Tool, 3 formats), `tool_providers.py` (tool calling + images for Claude/OpenAI/Gemini), `tool_loop.py` (errors, timeouts, confirmation, step limit), `scripted.py` (offline stand-ins), `router.py` |
| `tool_calling/` | M4.11 | `weather_tool.py` (T1), `tool_errors_and_limits.py` (T2, T3), `bad_tools.md` (T4) |
| `support_assistant/` (tools) | M4.11–M4.13 | `order_tools.py` (get_order, start_return), `demo_order_lookup.py`, `demo_photo_return.py`, `router_demo.py`; `policy.py` adds `STORE_POLICY_TOOLS` (tools + photos) |
| `data_agent/` | M4.11–M4.15 | **graded mini-project starter**: SPEC, Kayal Mart database + read-only user, tool skeletons, guard tests, 10 eval questions + runner, README template, AI use log |
| `multimodal/` | M4.12 | receipt extractor **starter** (practice mini-project), 10 course receipts (8 photos, 2 PDFs) + `expected.jsonl`, `score_receipts.py`, `image_cost.py`, `menu_reader.py`, support photos |
| `routing/` | M4.13 | `router_lab.py` (R1, R2): always-big vs cascade vs by-sensitivity, fallback; 30 labelled messages |
| `gpu/` | M4.13 | `memory_calc.py` (Q1), `vllm_awareness.md` |
| `llm/caching.py` | M4.16 | prompt-cache rules and prices for 9 models (dated), cached calls for Claude/OpenAI/Gemini, an offline cache simulator |
| `prompt_ops/caching/` | M4.16 | `nila_kart_prompt.py` (the long stable prompt), `order_matters.py`, `cache_calls.py`, `saving_calculator.py`, `response_cache.py`, `exercise_c1_reorder.py` |
| `prompt_ops/injection/` | M4.16 | `attack_list.jsonl` (20 attacks: **test your own apps only**), `demo_bot.py` (6 defence layers), `redteam.py`, `make_menu_pdf.py` + `pdf_injection_demo.py` |
| `finetune/` | M4.17 | `decide.py` (prompt / RAG / fine-tune guide), `make_datasets.py` + `data/` (course-made), `lora_mini/` (LoRA in NumPy, CPU), `lora_colab/` (the class LoRA lab notebook, Colab T4), `intent_lab/` (optional) |
| `ship/` | M4.18–M4.20 | `limits.py` (rate limit + spending cap), `booking_eval/` (eval format, template, runner), `templates/` (README v2 sections, "done means" checklist, the 8-minute demo) |
| `coursedb.py` | M4.11 onward | tiny PostgreSQL helper (psycopg, or the `psql` program) |

**One app, growing.** `support_assistant/` is the latest version. From M4.06 it reads its system prompt from
`prompts/support_system/` (set `SUPPORT_PROMPT_VERSION`) and builds the context with `context.py`; M4.02–M4.05 slides
show the earlier `core.py` (system prompt from `policy.py`). Set `TRIAGE_PROVIDER` (e.g. `replay` or `claude`) to triage every
message before the reply (M4.07).

## Run the support assistant
```
LLM_PROVIDER=claude uvicorn support_assistant.server:app --reload --port 8000
# React: npm create vite@latest web -- --template react ; copy support_assistant/web/*.jsx and streamChat.js into web/src,
# add a proxy in vite.config.js:  server: { proxy: { "/api": "http://localhost:8000" } }
```

## Rules for M4
- The API key lives on the server only. The browser never calls a model directly.
- Every model call has a timeout and goes through `with_retries`. Look at the usage numbers on every call.
- Prompts live in files under Git with a changelog. Change one thing at a time and **run the eval set before and after**.
- Never trust model JSON: validate with Pydantic, retry **once** with the error, then fail clearly.
- Dates: put **today's date and IST** in the prompt, and check the answer in Python.
- Open models: read the **model card and licence** before you suggest one to a client. Compare models fairly: same messages, same prompt version, same check.
- Prices change: check them before quoting a client.
- A tool does ONE job, with a strict input schema. Read-only unless it must change data.
- Anything that changes data runs only after the customer says YES, enforced in code, not just the prompt.
- Every loop has a step limit; every tool call has a timeout; tool errors go back to the model.
- The data agent connects as a read-only user. Always.
- Shrink photos before sending them, and blur personal details before storing them.
- **Red-team only apps you own** or have written permission to test. The attack list is for your own booking assistant and the class demo bot.
- Prompt caching: stable part first, changing part last. Check the provider's minimum size and read the usage numbers to prove it works. Never cache personal or changing answers.
- The model is not a security boundary. Rules and permissions live in your code.

Libraries: see `requirements.txt`. Checked with FastAPI 0.168, Pydantic 2.13, psycopg 3.3, Pillow, pdfplumber 0.11 and PostgreSQL 16; the provider SDKs and Ollama need your own setup.
