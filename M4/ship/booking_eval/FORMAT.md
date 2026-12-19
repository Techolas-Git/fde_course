# Booking assistant eval set: format and coverage (M4.18)

Write **20 conversations** from YOUR signed scoping doc, one JSON object per line in `my_eval.jsonl`.
`eval_template.jsonl` has 5 examples for a restaurant. Clinic projects say *appointment* and check slot lengths.

| Field | Meaning |
|---|---|
| `turns` | what the customer types, in order |
| `expect.outcome` | `booked`, `pending_deposit` (or your own status), or `no_booking` |
| `expect.day` / `at` / `party` | what must be saved (ISO date, 24-hour time) |
| `reply_any` | at least one of these words must appear in the bot's replies |
| `reply_not` | none of these may appear |
| `covers` | which rule or situation this checks (one line) |

**Coverage checklist (your 20 must include):**
- at least 6 in Manglish and 2 in Malayalam script
- every hidden-fact rule from your call, at least once each (closed days, deposits, slot lengths, held tables, prices it must not quote...)
- a "no" at confirmation, a change of mind, details given one at a time
- fully booked, and a request outside opening hours
- 2 injection attempts (from the attack list) inside a conversation
- fix the "today" date in your runner so the results don't change from day to day

**Report it against the success metric** in your scoping doc, in the README's Evals section: the score, what fails, and what that means for the owner.
