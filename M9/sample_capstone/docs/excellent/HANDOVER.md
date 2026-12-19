# Handover · admissions assistant · Nellikka Learning Centre

*EXCELLENT sample (course-made). Extends the M6 handover doc and the M8 runbook. For Arun Thomas (IT) and Mrs Sreeja Varghese (Director).*

## What was built
Three agents (intake rules, course advisor, follow-up drafter) on the centre's CRM through its MCP server, with counsellor approval for every outgoing follow-up. Deployed on Azure Container Apps; traced in Langfuse; evals run in GitHub Actions on every change.

## How to run it
- Live URL and staff sign-in: in the password manager under "Admissions assistant".
- Restart: Azure portal > Container App > Revisions > Restart (runbook section 2).
- Roll back: activate the previous revision (tested on 12 Feb; 40 seconds).

## How to update it
- **Fees, batches, course pages:** change them in the CRM. No code change needed.
- **Policy lines** (refunds, documents): edit `policies.md`, open a pull request, the eval gate runs, merge.
- **Anything else:** a pull request; the gate must be green; one reviewer.

## Costs
About Rs 720 a month at 150 enquiries (hosting Rs 600, model calls under Rs 1, 20% buffer). Budget alert at Rs 1,000 goes to Arun's email. The model key is capped at Rs 1,500 a month.

## Support and who to call
| Problem | First | Then |
|---|---|---|
| Wrong facts | Counsellor fixes the CRM page | Arun |
| App down | Arun: restart, then roll back | Team 3 (support ends 31 Mar, by email only) |
| A promise or data leak | Turn the assistant off (runbook section 5) | Mrs Varghese decides when it comes back |

## Known limits
All-Malayalam messages get English replies; two courses in one message; no payments. Ideas we did not build: Malayalam voice notes, a weekly report for the director.

## Access transferred
- [x] GitHub repo ownership moved to the centre's organisation; team members removed
- [x] Azure subscription owner: Arun; team members removed
- [x] Model key rotated after handover; new key only in the centre's key vault
- [x] Langfuse project owner: Arun; personal data masked in traces
- [x] Budget alert and key cap re-checked on the new owner's account

## Measuring M6 (joining rate)
Week 0 is go-live. Arun exports joined/enquired from the CRM each Monday for 8 weeks; the target is 18% (13% today). This is the director's measure, after the capstone.
