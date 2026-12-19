# Take-home B · Kudamani Holiday Homes: booking enquiries to reply drafts

*Course-made brief. Kudamani Holiday Homes and every person, home and number here are made up; the data is synthetic.*

**From:** Saritha Pillai, owner, Kudamani Holiday Homes (three holiday homes near Alappuzha)

> Enquiries come by email and WhatsApp at all hours. I answer each one by hand: are the dates free, does the group fit, what will it cost. People book elsewhere if I'm slow. I want each enquiry read, checked against my calendar, and a reply drafted for me to approve. Never confirm a booking or offer a discount without me.

## Start
Copy `starter/` into a new repo of your own and copy this brief's `data/` folder into it (the public tests read `data/`). Run `python3 -m pytest -q`: the two public tests fail until you write the code.

## What to build (48 hours)
A small service or library that:
1. **Reads** each enquiry in `data/enquiries/` into structured fields (three writing styles).
2. **Checks** it against `data/homes.json` and `data/bookings.json`: missing dates, dates in the past, more guests than the home holds, dates already booked.
3. **Drafts one reply per enquiry** for the owner to approve: the price for the stay when it works, or a helpful alternative (another free home that fits) when it doesn't.

Use `today = 2027-02-15`. You may use an LLM for reading enquiries and wording replies, but the core must also run **offline without a model**, and you must show evals.

## The interface the reviewers will call (in `app/core.py`)
```
parse_enquiry(text: str) -> dict
    keys: name, guests (int), check_in, check_out (YYYY-MM-DD or None), home (home id like "H1", or None if any home)
check(enquiry: dict, homes: list[dict], bookings: list[dict], today: str) -> list[str]
    kinds: missing_dates, past_dates, over_capacity, unavailable   ([] when it works)
draft(enquiry, homes, bookings, today) -> dict
    {"status": "draft - awaiting owner approval", "home": id or None, "nights": int or None, "price": int or None, "text": str}
```
Stays are check-in to check-out (the check-out day is free for the next guest). Price = nights × the home's nightly rate. If no home is asked for, pick the smallest free home that fits. Never write "confirmed", and never offer a discount.

## What we judge (40 points)
| Area | Points |
|---|---|
| It works: the interface on our hidden cases | 10 |
| Evals and correctness: your evals, how you measured, the results | 8 |
| Code and tests: readable, tested, AI-written parts reviewed (say how) | 8 |
| README: assumptions, trade-offs, how to run, what's next | 8 |
| Communication: the questions you asked early, a 2-minute video | 6 |

## Rules
Same as every take-home: questions within the first 6 hours, AI tools allowed and declared, no keys or real data, repo link + 2-minute video before the deadline (late: −4), don't gold-plate.
