# M5 integration · CRM, Slack, OAuth, webhooks, idempotency (M5.06–M5.10)

M5 · FDE Program (Techolas AI Wing × Ztwin). Everything here runs against **your own free HubSpot
account and Slack workspace**, or fully offline against the **practice server** in `mock/`.

## Set up (10 minutes)
```bash
cd M5/integration
python -m venv .venv && source .venv/bin/activate      # Windows (WSL): same commands
pip install -r requirements.txt
cp .env.example .env                                   # fill it in (see the Setup Guide)
psql "$DATABASE_URL" -f sql/dedupe.sql                 # the idempotency tables
python -m crm.setup_properties                         # custom CRM properties (safe to re-run)
pytest -q tests                                        # all green except Ex 10 until you write it
```
No accounts yet, or no internet? Run `python mock/mock_server.py` and use the practice values at the end of `.env.example`.

## What is where
| Folder | What | Unit |
|---|---|---|
| `crm/` | HubSpot client (`hubspot.py`), phone normalising, upsert writer, CRM demo + lab, pagination | M5.06 |
| `templates/` | `FIELD_MAPPING.md`, `INTEGRATION_CHECKLIST.md` | M5.06, M5.08 |
| `oauth/` | Slack OAuth install (authorization code flow), token store, refresh | M5.07 |
| `slack/` | Block Kit alert, Slack client, interactivity (button clicks) server, alert demo, Block Kit validator | M5.07 |
| `webhooks/` | HMAC signing, the safe receiver, the **replay tool**, replay demo | M5.08 |
| `idem/`, `sql/` | dedupe store on PostgreSQL (`ON CONFLICT DO NOTHING`) | M5.08 |
| `lead_flow/` | normalise, LLM qualify (checked + fallback), replies (English + Malayalam), working hours, **flow_starter.py** | M5.09–M5.10 |
| `n8n/` | reference workflows (lead flow, Slack clicks, 9 AM queue flush) + their Code-node JavaScript | M5.06–M5.10 |
| `tools/` | `click_button.py` (pretend to be Slack), `n8n_stub.js`, `workflow_check.py` (duplicate-risk checker) | M5.07–M5.10 |
| `exercises/` | starters for the 13 exercises | M5.06–M5.10 |
| `data/` | 10 course-made test enquiries (never real people) | M5.06–M5.10 |

## The demos
```bash
python -m crm.crm_demo          # enquiry -> contact + deal, run twice: still one of each
python -m slack.alert_demo        # alert with buttons -> click -> CRM stage + message edited
python -m webhooks.replay_demo     # same webhook x3: naive 3/3/3, idempotent 1/1/1; forged + stale -> 401
```

## Rules for M5
- Secrets go in `.env` / n8n credentials only. Never in Git, chats or screenshots. If one leaks: rotate it.
- Test data only: course-made leads. Never put a real enquiry into your sandbox.
- AI tools (Antigravity / Gemini Code Assist) are the default: keep your AI use log, and be ready to explain every line.
