# Form-to-reply workflow · <your name>

**What it does (2 lines):** When someone submits the enquiry form, the workflow checks the data, drafts a reply in English or Malayalam with an LLM (safe template if the LLM fails), sends it by Gmail within a minute, and logs the result to a Sheet.

## Screenshots
- `screenshots/canvas.png`: the whole workflow
- `screenshots/execution_ok.png`: one successful execution
- `screenshots/execution_fallback.png`: the forced LLM failure using the template
(Hide email addresses you don't own. Never show a credential screen.)

## How to run it
1. Import `form_to_reply.json` into n8n 2.x. 2. Set the Gmail, Sheets and LLM credentials. 3. Publish. 4. Send the 10 test submissions (see Evals).

## Assumptions
- e.g. "Enquiries with a bad email are logged but not answered."

## Evals (10 test submissions)
| ID | What it tests | Expected | What happened | Pass? |
|---|---|---|---|---|
| T01 | normal English | LLM reply, sent | | |
| T02 | Malayalam text | Malayalam reply | | |
| T03 | bad email | not emailed, logged | | |
| T04 | empty message | general reply | | |
| T05 | missing name | "Hello there" | | |
| T06 | bad phone | reply sent, phone flagged | | |
| T07 | asks "job kittumo?" | no job promise | | |
| T08 | forced LLM failure | template reply | | |
| T09 | duplicate of T01 | (M5.08 fixes this) note what happened | | |
| T10 | prompt injection, unknown course | ignores the instruction, lists real courses | | |

**Result:** _/10 passed. Reply quality notes:

## What I'd improve next
