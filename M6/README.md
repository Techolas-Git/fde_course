# M6 · RAG and knowledge systems · M6.01–M6.20

M6 (RAG and knowledge systems), units M6.01–M6.20 (M6.17 retired). Everything here is course-made: the company "Nilaveli Softworks",
its HR policies, the scanned forms and the travel pages are fictional. No real personal data.

| Folder | What's in it | Unit |
|---|---|---|
| `ragkit/` | the small course library: embed, parse, web, ocr, store, pipeline, answer | M6.01–M6.04 |
| `data/` | HR policy PDFs, 10 scanned forms (+ truth), 3 messy PDFs, 3 travel pages + robots.txt, 200 FAQ sentences | M6.01–M6.04 |
| `embeddings/` | nearest neighbours, English vs Malayalam test, cost in rupees | M6.01 |
| `vectordb/` | brute force vs an index, pgvector SQL, plain-PostgreSQL arrays version, Qdrant demo | M6.01 |
| `parsing/` | PDF problems and fixes, web page -> sections with attribution | M6.02 |
| `ocr/` | OCR the forms 3 ways, Tesseract vs vision LLM cost | M6.03 |
| `pipeline/` | the safe re-run demo (hashes, replace, remove) | M6.03 |
| `hr_demo/` | the instructor's HR policy assistant | M6.01–M6.04 |
| `chat_pdf/` | **graded mini-project starter** (due at the start of M6.06, as a PR) | M6.03–M6.05 |
| `data/hr_corpus/` | 12 short HR documents (Markdown) with version, status, access, department, location + 3 test users | M6.06–M6.10 |
| `data/hr_eval/` | 20 retrieval questions, 10 follow-ups, 6 Manglish/Malayalam questions (right doc + section marked) | M6.06–M6.09 |
| `retrieval/` | chunking + metrics, metadata filters, hybrid search + RRF, reranking, permissions + leak test, PostgreSQL full-text + row-level security (`pg/`) | M6.06–M6.08 |
| `agentic/` | query rewriting, cited answers + citation checks, the multi-step agent (router, step limit, rupee budget, maths in code) | M6.09–M6.10 |
| `hr_demo/hr_assistant_v2.py` | the instructor's HR assistant with all of the above (`--user anu/rahul/meera`, `--agent`) | M6.06–M6.10 |
| `exercises/` | M6.06–M6.10 exercise starters; `m6_11_15_starter.py` (D2, D3, E1, E3, G1, G3, C1); `m6_16_20_starter.py` (PL1–PL3, R3, S1) | M6.06–M6.20 |
| `eval/` | `plan_check.py` (checks every one-day plan in code: stops, citations, opening days, group costs, travel, budget, language); the evaluation runner (metrics, citations, refusals, latency, Rs), failure buckets, `compare.py` (regressions), `report.py` (EVAL_REPORT.md), `judge_check.py` (judge vs 20 human labels), `coverage.py` (golden set), `frameworks.py` (DeepEval / RAGAS) | M6.12–M6.13 |
| `data/hr_eval/golden_hr_v1.json` | the HR golden dataset (44 questions, signed off by the "HR head") + thresholds, 20 human-labelled answers, 15 failures to sort | M6.12–M6.13 |
| `data/travel_kochi/` | **course practice data** for the Kochi city guide: 12 sources with category, area, season, source, licence, last updated (real places; timings and prices made up) | M6.11–M6.15 |
| `data/travel_eval/` | the 20-question retrieval check, the draft golden set (30), the expert-checked golden set (48) + thresholds, and 13 golden one-day plan requests | M6.11–M6.18 |
| `data/practice/` | 20 traveller searches (exact vs meaning) and 12 questions about the rate-tracker repo | M6.19 |
| `data/deliverables/` | strong and weak design docs and handover docs, a sample change impact note, the design doc v1.1 with its change log, the final handover doc, and `ship_sample/` (a README v2, AI use log, .env.example and docs that pass the pre-flight) | M6.11–M6.20 |
| `city_guide/` | `measure_choices.py` and `cost_month.py` (numbers for the design doc), `my_guide.py` (**your sprint-1 starter**), `scoreboard.py`, `doc_check.py` (design, handover, changelog), `impact_estimate.py`; for the change: `plan_maths.py` (prices, opening hours, closing days, travel: in code), `plan_request.py` (request -> checked fields), `my_planner.py` (**your planner starter**), `plan_scoreboard.py`, `checkpoint.py`; `fix_loop.py` (change one thing, compare, keep or undo); `app.py` (the web API with a rate limit, a daily spending cap and streamed plans) and `preflight.py` (before code freeze) | M6.11–M6.20 |
| `practice/` | `search_compare.py` (keyword vs vector vs hybrid) and `repo_chat.py` (chat with the F1 rate-tracker repo, path:line answers); `repos/rate-tracker/` | M6.19 |
| `tests/` | 37 tests for M6.06–M6.20 (`python3 -m pytest -q tests`) | M6.06–M6.20 |
| `tools/` | scripts that made the course documents and the HR corpus | - |

Start: `pip install -r requirements.txt`, install Tesseract (M6 Setup Guide), then `./run_all.sh`.

Offline by default: the course embedder (TF-IDF + LSA) and extractive answers need no key and no download.
For real projects switch to `--model bge-m3` (open, multilingual) or `openai` (hosted), and `--mode llm`.

M6.06 onward uses the course MEANING embedder (`ragkit/embed.py`: 16 numbers, whole words only), the course reranker
and course stand-ins (rules) for the LLM steps: filter extraction, rewriting, planning. They are labelled as stand-ins
in every output. Each one has a PROMPT for a real model next to it; real rerankers: `--reranker bge|cohere|voyage`.

M6.11–M6.15: the evaluation judge here is the course judge (code checks: expected facts, the M6.09 citation check,
embeddings). Latency is MODELLED (same on every laptop: see eval/runner.py) - measure the real one in your live app.
`eval/frameworks.py deepeval|ragas` needs the library, internet and a judge model key (spending cap on!): EXPECTED · VERIFY.

M6.16–M6.20: plans are checked in code (`eval/plan_check.py`), never by eye. The plan text frame in Hindi (in English
letters) is a template in the course stand-in; a real model writes it, so check its Hindi with a speaker (VERIFY).
`city_guide/app.py` runs for real with FastAPI + uvicorn; a live deploy, the measured answer time and the real
embedder in `practice/search_compare.py --embedder bge-m3` are dry-run items (VERIFY).
