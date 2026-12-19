# M5 production · sync jobs, failure drills, self-hosting n8n, evals (M5.11–M5.15)

Everything here runs on a laptop with Python 3.10+ and nothing to install. The `mocks/` server stands in for
the form, the CRM, Slack, the reply channel and the LLM, so you can practise breaking things safely.

| Folder | What's in it | Unit |
|---|---|---|
| `mocks/mock_services.py` | one local server for every outside system + drill switches (`/admin/set`) | M5.11–M5.13 |
| `sync/reconcile.py` | the daily form ↔ CRM reconciliation job: checkpoint, pages, resume, holding place, report | M5.11 |
| `errors/retry.py`, `errors/alerter.py` | retries with backoff + a limit; one alert per incident | M5.11 |
| `flow/` | the lead flow in Python (a twin of the n8n workflow) + its signed webhook front door | M5.11, M5.13 |
| `drills/` | `burst_sender.py` (50 at once) and `run_drills.py` (all 5 drills + a drill record) | M5.11 |
| `n8n/workflows/` | n8n exports: daily reconciliation + the error workflow | M5.11–M5.12 |
| `selfhost/` | Docker Compose recipe, `.env.example`, nginx config, backup/restore, smoke test, backup drill | M5.12 |
| `replay/replay.py` | the signed-webhook replay tool from M5.08 | M5.12–M5.13 |
| `evals/` | the 20-enquiry suite and the eval runner | M5.13 |
| `tools/` | `check_workflow.py` (production-ready review) and the Code-node test stub | M5.11–M5.13 |
| `templates/` | RUNBOOK.md, DRILL_RECORD.md, SUITE_RESULTS.md | M5.11, M5.13 |
| `exercises/` | starters for exercises 1-6, 9, 10 | M5.11–M5.15 |
| `interview_prep/pc_set6/` | Practical Coding Set 6 (homework) | M5.15 |

## Quick start
```bash
python3 data/make_sample.py          # 120 course-made enquiries, 6 missing from the CRM
python3 mocks/mock_services.py       # terminal 1
python3 sync/reconcile.py --fresh    # terminal 2: finds and fixes the 6
python3 flow/intake_server.py        # terminal 3 (for drills and evals)
python3 drills/run_drills.py
python3 evals/run_evals.py
python3 -m pytest -q tests
```
All names, phones and enquiries are made up for the course. Never put real enquiries in the mocks or the CRM sandbox.
