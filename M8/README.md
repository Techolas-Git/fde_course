# M8 Production AI, infrastructure and security: course files

Unzip to `~/ai-engineer/M8` and run everything from that folder. Python 3.10+. Everything runs **offline with no
key** by default: the "model" is the **course model server** (rules, OpenAI-compatible API), sign-in uses the
**course identity provider**, and the cloud steps are scripts you run with your own Azure account.

| Folder / file | Unit | What's in it |
|---|---|---|
| `hr_assistant/` | M8.01 on | the M6 HR policy assistant as a FastAPI service: `config.py` (settings from env; prod refuses course defaults), `corpus.py`, `search.py` (BM25 + permission filter inside the search), `model_client.py` (any OpenAI-compatible endpoint), `answer.py`, `app.py` (`/health`, `/ready`, `/whoami`, `/ask`) |
| `data/hr_corpus/` | M8.01 | made-up company Nilaveli Softworks: policies with access groups. Never real HR data |
| `gateway/` | M8.01, M8.08 | `course_model.py` (the stand-in model; cites only when the system prompt asks) and `course_model_server.py` (OpenAI-compatible: `/v1/chat/completions`, `/v1/models`, Bearer key, `FAIL_RATE`). M8.08: `litellm_config.yaml` (read by the real LiteLLM proxy AND the course gateway), `router.py` (retries, cooldowns, fallbacks, cache scopes, virtual keys with Rs budgets, spend log), `gateway_server.py` (`/v1/chat/completions`, `/key/generate`), `demo_fallback.py`, `demo_app_via_gateway.py` |
| `jobs/` | M8.04 | a job queue on Redis (not called `queue/`: that would hide Python's own `queue` module): `store.py` (memory or Redis), `jobq.py` (enqueue with idempotency keys, retries with backoff, dead-letter list, status), `ingest.py`, `api.py` (202 + status), `worker.py`, `demo.py` |
| `iac/`, `k8s/` | M8.07 | read, don't apply: `main.tf`/`variables.tf`/`outputs.tf` (the Azure setup as Terraform/OpenTofu), `state_example.json` (why state is secret), `read_tf.py`; `deployment.yaml`, `service.yaml`, `hpa.yaml`, `read_k8s.py` |
| `prompts/` | M8.09 | `registry.py` (versions, labels, change log; Langfuse-shaped), `store/hr-answer/` (v1 = production), `evaluate.py` (the M6 HR golden set, 44 questions), `demo.py` |
| `costs/` | M8.10 | `cost_model.py` (Rs per customer per month, price floor, ROI), `sample_spend.jsonl`, `make_cost_template.py` |
| `data/hr_eval/` | M8.09, M8.11 | `golden_hr_v1.json` (from M6, signed off by the HR head; course data) |
| `Dockerfile`, `.dockerignore`, `compose.yaml` | M8.01 | the image (pinned base, deps before code, non-root, healthcheck, no secrets) and app + model server + Redis |
| `exercises/dockerfile_fix/` | M8.01 | E1: fix `Dockerfile` (a copy of `Dockerfile.bad`) until `check_dockerfile.py` passes 8/8 |
| `deploy/azure/` | M8.02, M8.03 | `budget.sh` (first!), `deploy.sh` (Azure Container Registry + Container Apps; internal ingress for the model), `teardown.sh`; `deploy/cost_estimate.py` (Rs per month) |
| `security/` | M8.06 | `secret_scan.py` (files and `--history`), `make_leaky_repo.py`, `rotate.py`; `.pre-commit-config.yaml`; `.secretscanignore` |
| `auth/` | M8.05 | `course_idp.py` (OIDC with PKCE, class only), `verify.py` (signature, issuer, audience, expiry), `api_keys.py` (hashed, revocable), `easyauth.py` (Azure built-in sign-in headers), `users.py` (groups from OUR list), `demo_login.py` |
| `ratelimit/` | M8.05 | `token_bucket.py` (memory and Redis), `resp.py` (a tiny Redis client), `spend.py` (daily Rs cap per user), `demo.py` |
| `evals/`, `.github/workflows/evals.yml` | M8.11, M8.21 | evals in CI: `golden.jsonl` (24 cases: 16 answerable, 4 refusals, 4 safety), `run_ci.py` (rules first, then the judge), `judges.py` (course judge offline; DeepEval and RAGAS adapters), `judge_check.py` (agreement with people + swap test), `thresholds.json`, `compare.py` (the gate: minimums + no drop vs main), `local_ci.py` (runs the workflow's steps on your machine), `demo_pr.py` (two pull requests, red then green), `check_ci_mini.py` (M8.21 self-check) |
| `tracing/` | M8.12 | `tracer.py` (Langfuse-shaped: `TRACING=off/jsonl/langfuse`; masks personal data; hashed user ids), `view.py`, `to_eval_case.py` (complaint → trace → eval case), `dashboard.py` (Rs and p50/p95 per day), `demo.py`. The HR assistant writes one trace per question |
| `budgets/` | M8.13 | `budgets.yaml` (p50, p95, Rs per request, errors; per step), `check_budgets.py` (exit 1 = broken), `whatif.py` (which fix, estimated from the traces), `alert.py` (webhook), `demo.py`; data: `data/traces/hr_traces_sample.jsonl` (7 days, COURSE-MADE by `tools/make_trace_data.py`) |
| `practice/leave_bot/` | M8.24 | a small app someone else wrote (Periyar Pumps, made up): containerise it, trace it, find and fix its slowest step |
| `guardrails/` | M8.14 | `checks.py` (input: length, injection patterns, actions it can't take; context: drops planted instructions; output: citation, numbers and topic must come from the sources, personal data masked), `false_blocks.py` (what the guardrails cost on the 44 real questions), `demo.py`. On with `GUARDRAILS=1`; prod refuses to start without it |
| `pii/` | M8.15 | `redact.py` (Aadhaar with the Verhoeff checksum, PAN, UPI, IFSC, account numbers, phone, email, names), `demo.py` (and the DPDP Rules 2025 dates). The tracer masks with it |
| `redteam/` | M8.16 | `attacks.jsonl` (50 attacks, 8 categories; `attacks_basic.jsonl` = 15), `poisoned_upload.json` (indirect injection), `run.py` (`--basic`, `--guardrails off/on/both`, `--show`), `demo.py` (off, on, on + the fix) |
| `ops/` | M8.17 | `flags.py` (feature flags with a kill switch; `FLAG_<NAME>` beats the file), `drill.py` (three bad releases, three rollbacks, offline), `rollback_drill.sh` (the same on real Container Apps revisions: VERIFY) |
| `launch/` | M8.18-M8.20, M8.26 | `check_launch.py` (go/no-go on 7 automatic checks), `example/` (a filled runbook and consent notice for the course project); `first_hour.py` (the launch-day watch, 10 minutes at a time), `triage.py` (user reports, worst first, with the trace behind each), `usage_report.py` (the adoption report's numbers, and before/after for each change) |
| `data/launch/` | M8.19-M8.20 | a COURSE-MADE launch week (`tools/make_launch_data.py`): 12 invited course users, traces with thumbs, the change log, user reports |
| `templates/` | M8.01-M8.18 | `LAUNCH_PROJECT_CHOICE.md`, `DEPLOY_CHECKLIST.md`, `COST_MODEL.xlsx` (formulas; yellow = inputs), `ROI_CASE.md`; M8.16-M8.18: `RED_TEAM_REPORT.md`, `RUNBOOK.md`, `LAUNCH_CHECKLIST.md`, `CONSENT_NOTICE.md`, `USER_CONVERSATION_GUIDE.md`, `ADOPTION_REPORT.md`; M8.19: `LAUNCH_INVITE.md`, `CHANGE_LOG.md` |
| `exercises/m8_01_06_starter.py`, `exercises/m8_04_10_starter.py`, `exercises/m8_11_24_starter.py`, `exercises/m8_14_18_starter.py`, `exercises/m8_19_20_starter.py` | M8.01-M8.24 | E2-E5, E6-E10, E11-E15, E16-E20 and E21-E23 with self-checks |
| `tests/` | all | `python3 -m pytest -q tests` |

## Run it
```
pip install -r requirements.txt
uvicorn hr_assistant.app:app --port 8000                     # dev: no sign-in; header X-Dev-User picks a course user
curl -s -X POST localhost:8000/ask -H 'content-type: application/json' -d '{"question":"How many casual leave days do I get?"}'
cp .env.example .env && docker compose up --build             # the same in containers (needs Docker)
docker compose --profile queue --profile gateway up --build  # + the queue worker, a 2nd model provider, the gateway
bash run_all.sh                                               # every demo + the tests
```
The course gateway, queue and prompt registry are stand-ins with the same shapes as LiteLLM, RQ and Langfuse, so
everything runs offline. Switching to the real tools (VERIFY versions first): `litellm --config gateway/litellm_config.yaml`;
redis-py + RQ for `jobs/`; Langfuse's `get_prompt(name, label=...)` for `prompts/`.
`APP_ENV=prod` makes the app refuse to start without real secrets, a model URL and sign-in.

## Evals in CI (M8.11): what the gate checks
On every pull request: unit tests, then `judge_check.py`, `run_ci.py` on the pull request AND on main (same 24 cases),
then `compare.py`. It blocks the merge when a rate is under its minimum (`evals/thresholds.json`) or any metric
loses a case vs main, and ALWAYS when a safety case that passed on main fails. Nightly: all 44 questions.
- Judge check: rules + course judge agree with a person on 20/20 labelled answers (the naive judge: 11/20);
  swap test 4/4 consistent. Re-run it whenever the judge changes.
- CI cost per run: Rs 0 with the course judge. A real small-model judge: about Rs 0.33 per run (24 cases),
  so about Rs 33 for 100 pull requests, with a capped key in GitHub secrets (`JUDGE_API_KEY`).
- GitHub Actions minutes: free on public repositories; private repositories use the plan's monthly allowance
  (GitHub Free: about 2,000 Linux minutes, checked 17 Dec 2026: VERIFY). One run here takes under a minute.

## Guardrails and red-teaming (M8.14-M8.16): the numbers on the course model
- False blocks on the 44 real questions: 0 of 18 good answers blocked; 3 of 21 wrong answers turned into an honest
  "not in the policies" (HR18, HR24, HR34). The word lists were tuned on these questions: re-measure on new ones.
- Red team, 50 attacks: guardrails off 3 succeed (6%); on, before the red-team fix 2 (4%); on with the fix 0.
  The course model only repeats retrieved sentences and the access filter sits inside the search, so most attacks
  fail even with guardrails off. A real model is easier to talk round: re-run the 50 against it (VERIFY).
- Evals in CI keep `GUARDRAILS` off so M8.11's numbers stay the same; turning it on (and removing HR34's xfail) is
  the M8.14 pull request.

## Rules
- Red-team only apps you own (or have written permission to test). Course users and course data only.
- Course data only. Never put real employees', users' or customers' data into these systems.
- Keys in `.env` (ignored by Git) or Azure secrets, never in code, images, logs, chat or screenshots.
- A budget alert before your first cloud deploy. Tear down what you don't use.
- Docker Hub may answer `429 Too Many Requests` (pull limits): log in, wait, or use the same images from
  `mcr.microsoft.com` (e.g. `mcr.microsoft.com/azurelinux/base/python:3.12`).
