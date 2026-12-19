# Job-hunt agents: "done means" (M7.16 → M7.19)

Tick an item only when you can SHOW it (a test, a scenario, a log line, a link). The first three are **must**:
without them, the demo doesn't go ahead.

| # | Done means | How you show it | Done? |
|---|---|---|---|
| 1 | **Approval before apply** (must): nothing is applied without the job seeker's yes; a senior role needs the coach too | scenarios S01-S04, and the code line that checks the approval before the apply tool | ☐ |
| 2 | **Daily limit** (must): at most 3 applications a day per client, enforced in code | scenario D01; 4 approved → 3 applied | ☐ |
| 3 | **Audit log** (must): every find, write, approve, reject and apply is logged with who and when | one run's log, shown | ☐ |
| 4 | Top 3 matches with specific reasons for every course resume; never the client's current employer | the finder on R01-R08; scenario M03 | ☐ |
| 5 | Letters use only resume facts; a career break is stated, not hidden | fact_check + scenarios L01-L04 | ☐ |
| 6 | The change agreed in M7.15 works as agreed (follow-ups also need approval) | the change impact note + scenarios C01-C03 | ☐ |
| 7 | An eval suite of 20+ scenarios, run, with results against the success metric in README v2 | `run_evals.py` output; the metric line | ☐ |
| 8 | Reliability: job board down → an honest stop with nothing applied; timeouts; a spending cap per run and per day | scenario R01; the limits in code | ☐ |
| 9 | Deployed: a live link with rate limits and spending caps (app and provider console); no secrets in the repo | the link; the caps; a secrets scan | ☐ |
| 10 | Handover pack: README v2 (with Evals), the final risk and approval register, AI_USE_LOG.md, a 2-minute video, status update #3 | links in the README | ☐ |

**Ready for demo day** = all 3 must items done and at least 8 of 10 in all (exercise E20 checks exactly this).
**Code freeze** (M7.19 Part A): tag the commit you'll demo, e.g. `git tag demo-day && git push --tags`.
