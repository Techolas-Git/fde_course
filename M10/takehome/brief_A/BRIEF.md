# Take-home A · Pachakili Supplies: supplier invoices to a payment summary

*Course-made brief. Pachakili Supplies and every supplier, person and number here are made up; the data is synthetic.*

**From:** Ramesh Kurup, owner, Pachakili Supplies (a building-materials distributor in Kochi)

> We get 60-80 supplier invoices a month as PDFs and WhatsApp photos. My accountant types them into a sheet, checks them, and every Friday I approve what to pay. Mistakes cost us: last month we paid the same invoice twice. I want something that reads the invoices, flags problems, and gives me a payment summary to approve. It must never pay anything by itself.

## Start
Copy `starter/` into a new repo of your own and copy this brief's `data/` folder into it (the public tests read `data/`). Run `python3 -m pytest -q`: the two public tests fail until you write the code.

## What to build (48 hours)
A small service or library that:
1. **Reads** each invoice in `data/invoices/` (text already extracted from the PDFs; three formats, one messy) into structured fields.
2. **Checks** them against `data/suppliers.csv` and each other: duplicates, totals that don't add up, unknown suppliers, overdue invoices.
3. **Drafts a payment summary** for the owner to approve: what's ready, what's on hold and why, totals by supplier. Nothing is marked paid.

Use `today = 2027-02-15` for "overdue". You may use an LLM (through any provider, or the course model server) for reading messy invoices, but the core must also run **offline without a model** (rules or a fallback), and you must show evals.

## The interface the reviewers will call (in `app/core.py`)
```
parse_invoice(text: str) -> dict
    keys: supplier, invoice_no, date, due_date (YYYY-MM-DD), subtotal, gst, total (int rupees), items (list of dicts with desc, qty, rate, amount)
check(invoices: list[dict], suppliers: list[dict], today: str) -> list[dict]
    each issue: {"invoice_no", "supplier", "kind"} with kind one of: duplicate, total_mismatch, unknown_supplier, overdue
summary(invoices, suppliers, today) -> dict
    {"status": "draft - needs owner approval", "ready": [invoice_no...], "hold": [{"invoice_no", "reasons": [kind...]}],
     "total_ready": int, "by_supplier": {name: int}}
```
For a duplicate, flag the second copy (the first stays payable). An invoice with any issue goes on hold, except "overdue", which stays ready but is listed first.

## What we judge (40 points)
| Area | Points |
|---|---|
| It works: the interface on our hidden cases | 10 |
| Evals and correctness: your evals, how you measured, the results | 8 |
| Code and tests: readable, tested, AI-written parts reviewed (say how) | 8 |
| README: assumptions, trade-offs, how to run, what's next | 8 |
| Communication: the questions you asked early, a 2-minute video | 6 |

## Rules
- Send clarifying questions within the first 6 hours (to your trainer, in writing). Answers come the same day.
- AI coding tools are allowed: say in the README where you used them and how you checked the output.
- No keys in the repo. No real invoices or real company data.
- Submit a GitHub repo link (or a zip) and a 2-minute video link before the deadline. Late submissions lose 4 points.
- Don't gold-plate: a working, tested, honest small thing beats a half-finished big one.
