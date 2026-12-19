# 48-hour take-home briefs (M10.03)

Two course-made briefs. Your trainer tells you which one is yours (A or B); batches alternate so answers don't travel.

| Brief | Company (made up) | The job |
|---|---|---|
| `brief_A/` | Pachakili Supplies, a building-materials distributor | Supplier invoices → checks → a payment summary for the owner to approve |
| `brief_B/` | Kudamani Holiday Homes, three holiday homes | Booking enquiries → calendar checks → reply drafts for the owner to approve |

Each brief has `BRIEF.md` (read it twice: what's asked AND how it's judged), `data/` (synthetic, made by `make_data.py` with a fixed seed) and `starter/` (the interface, two public tests, a README template, `.env.example`, `.gitignore`).

**Start:** copy `starter/` into a new repo, copy the brief's `data/` into it, run `python3 -m pytest -q`. The two public tests fail until you write the code. Reviewers run more, hidden cases against the same interface.
