# RUNBOOK: <Project name> lead automation
**For:** the admissions team (not engineers) · **Owner:** <your name, phone> · **Last checked:** <date>
**Where it runs:** https://n8n.example.in (editor: office / VPN only) · **Backups:** nightly 01:30, kept 14 days

## How to read this page
Each alert in Slack `#automation-alerts` has a number. Find the number below. Do the steps in order. Stop when it works.

| # | The alert says | What it means for you | Check first | How to fix / restart | Who to call |
|---|---|---|---|---|---|
| 1 | CRM token expired | New leads still get a reply, but they wait in the holding place instead of the CRM. Nothing is lost. | | | |
| 2 | CRM unavailable | | | | |
| 3 | LLM unavailable | | | | |
| 4 | Slack down | | | | |
| 5 | Reply channel down | | | | |
| 6 | Reconciliation: N enquiries in the holding place | | | | |

## Re-run the sync by hand
1. ...

## If you can't fix it in 30 minutes
Call <name, phone>. Tell them: the alert number, the time it started, and what you already tried.
