# M5 · Workflow automation and enterprise integration

FDE Program · Techolas AI Wing × Ztwin. Course files for M5. Unzip into `~/ai-engineer/M5`. This README covers M5.01–M5.05 (n8n, LLM steps, messaging, discovery); later units add their own folders.

## What's here
| Folder | What it is |
|---|---|
| `demo/feedback-sorting/` | The instructor demo: Nila Kart's customer-feedback workflow. `workflows/` has the n8n exports (v1, v2+v3, weekly summary, WhatsApp variant). `code-nodes/` has the JavaScript inside each Code node. `simulate_flow.js` runs that logic outside n8n. |
| `data/` | Course-made data: 30 feedback rows, LLM reply fixtures (including 5 broken replies), 10 test submissions, a courses sheet (example fees, not real ones). |
| `webhook/` | `mock_n8n.py`, a stand-in for n8n's test and production webhook URLs, and `send_enquiry.sh` to call it with curl. |
| `mini-project/form-to-reply/` | **Graded mini-project.** Starter workflow, the `Check enquiry` Code node, a starter `Check reply` node, the reply prompt, a fake LLM and `run_tests.js`. |
| `email-summariser/` | Practice mini-project brief. |
| `exercises/` | The planted-error workflow (Exercise 4) and `cost_calculator.py` (Exercises 10 and 13). |
| `lead-to-enrolment/` | Graded project overview and the discovery-call prep sheet. |
| `interview-prep/` | Practical Coding Set 4 (webhook payloads) and Interview Prep Set 15 (A/B). No AI tools for these. |
| `tools/` | `check_workflow.js` lints an export before you commit it. `n8n_stub.js` runs Code-node JavaScript outside n8n. |

## Quick start
```bash
node demo/feedback-sorting/simulate_flow.js           # the demo's logic, end to end
node mini-project/form-to-reply/run_tests.js          # your 10 test submissions
node tools/check_workflow.js demo/feedback-sorting/workflows/*.json
python3 webhook/mock_n8n.py                           # then, in a 2nd terminal: ./webhook/send_enquiry.sh
python3 exercises/cost_calculator.py
```

## Importing a workflow into n8n
In n8n: **Workflows → Create → ⋯ menu → Import from File**, pick the `.json`. Then open every node with a red warning and choose your own credential (exports never contain secrets: you will see `REPLACE_ME`). Replace `PASTE_YOUR_SHEET_ID` with your Google Sheet's ID (the long part of its URL).

These exports were written for n8n 2.x, which is what `npx n8n` installs (from n8n 3.0, released as stable on 1 Dec 2026, self-hosted n8n runs only in Docker; 2.x gets security fixes until at least Dec 2027). If a node shows as unknown after import, delete it and add the same node again from the panel.

## Rules for M5
- Build with n8n; use Antigravity or Gemini Code Assist for any code steps, to explain an export, or to write your README. Log what you asked and what you changed in `AI_USE_LOG.md`.
- Every workflow you submit lives in Git as exported JSON, with a README, screenshots and an Evals section.
- Never commit credentials or paste keys into nodes. Run `tools/check_workflow.js` before every commit.
