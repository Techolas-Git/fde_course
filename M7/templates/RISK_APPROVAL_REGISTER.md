# Risk and approval register: [project name]

Version [x] · after the discovery call on [date] · owner: [your name]

Every action the agents could take, what could go wrong, and whether a person must say yes first. Build the approval steps from this table, and keep it updated when the client changes something (M7.15).

**Success metric agreed in the call:** [e.g. "8 of 10 approved applications match the client's stated preferences, and 0 applications go out without approval"]

| # | Action the agent could take | What could go wrong | Who could be harmed | Approval needed? (who) | How it is checked (test or log) |
|---|---|---|---|---|---|
| 1 | Search the course job board | Wrong filters; misses good jobs | The job seeker | No | Eval scenarios: good match, poor match |
| 2 | Score a job against the resume | Score with no reason; bias against a career gap | The job seeker | No (reasons shown) | Scores must have reasons; gap scenario |
| 3 | Draft a cover letter | Invents experience; wrong company name | Job seeker, coach's reputation | Yes, the job seeker (senior roles: the coach too) | Every claim traced to the resume |
| 4 | Apply | Applies without asking; applies twice; past the daily limit | Job seeker | **Always** | Apply only with an approval id; the daily limit; audit log |
| 5 | [your action] | | | | |

**Never automatic:** [list: e.g. applying, sending anything to an employer, sharing contact details]

**Personal data:** what is stored, why, for how long, and how a user deletes it: [ ]

**Open questions for the client:** [ ]
