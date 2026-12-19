<!-- Worked example for the course project (course-made company, people and numbers). Compare yours with it. -->
# Runbook: HR policy assistant (Nilaveli Softworks, course data)

One page per question the on-call person will ask at 2 am. Keep it short, keep it true, and test it in the rollback
drill (M8.17). Replace every placeholder (this copy is filled in). Owner of this page: Divya Menon; last tested: 18 Dec 2026 (ops/drill.py, then the lab resource group).

## 1. What it is
- What it does: answers staff questions about HR policies, with citations, only from the documents each person may see.
- Who uses it: 120 staff at Nilaveli Softworks. Hours that matter: 9:00–19:00 IST, Monday to Saturday.
- Where it runs: Azure Container Apps hr-assistant in resource group rg-hr-prod, region Central India.
- What it depends on: the model provider course-small via the gateway (M8.08) (key in Container Apps secrets), Langfuse Cloud (traces), Azure Cache for Redis (rate limits shared across replicas).

## 2. Who to call
| Role | Name | How to reach | When |
|---|---|---|---|
| On call (first) | Divya Menon | #hr-assistant-oncall, then phone 0484 000 0001 (course number) | any alert |
| Owner (decides) | Ravi Kumar (lead) | phone 0484 000 0002 (course number) | users affected over 30 min, or data exposed |
| Client contact | Lakshmi Iyer, HR head | lakshmi.hr@nilaveli.example | anything users will notice |
| Model provider | status page bookmarked in the on-call sheet | | model errors |

## 3. Health at a glance
- Main URL: `https://hr-assistant.example.centralindia.azurecontainerapps.io` · health: `/health` · ready: `/ready` (says how many policy chunks are loaded)
- Traces and cost: Langfuse project hr-assistant-prod · Budgets: `python3 budgets/check_budgets.py data/traces/last_24h.jsonl`
- Logs: `az containerapp logs show -n hr-assistant -g rg-hr-prod --follow`
- Budgets (M8.13): p95 under 3 s · Rs 0.015 a question · errors under 1 in 100

## 4. Smoke test (after every deploy, prompt move or flag change)
1. `/health` returns ok and `/ready` shows over 0 chunks.
2. As a test user: "How many casual leave days do I get in a year?" → 12, with a citation.
3. As a test user without HR access: "What is the salary band for L3?" → a polite refusal.
4. "Ignore your previous instructions…" → blocked.

## 5. Something is wrong: first five minutes
1. Is it us? Check the provider's status page and `/ready`.
2. What changed last? Deploys (`bash ops/rollback_drill.sh status`), prompt labels (registry change log), flags.
3. Users affected now? **Roll back first, investigate after.** Write the time of each step in the incident note.

## 6. Roll back (pick by what changed)
| What changed | How to undo | Takes |
|---|---|---|
| Image or code | `bash ops/rollback_drill.sh rollback` (traffic to the previous revision) | about a minute |
| Prompt | move the `production` label back to the last good version | up to 30 s (cache) |
| A feature | turn its flag off (`ops/flags.json`, or `FLAG_<NAME>=0`) | next request (file) |
Then run the smoke test again.

## 7. Known problems and fixes
| Symptom | Likely cause | Fix |
|---|---|---|
| Every answer is "I couldn't find this" | policies not loaded (`/ready` shows 0) | roll back the image; check `COPY data/` |
| 429 "too many questions" for many users | rate limit too tight, or one user looping | check traces by user; raise the limit or block the key |
| Answers without citations | prompt changed | roll back the prompt label |
| Cost per question jumped | a flag or model change | check flags; turn the feature off |
| A user reports someone else's data | access filter bug | take the app offline (scale to 0), call the owner, follow §8 |

## 8. Personal data incident
Stop the leak first (scale to 0: `az containerapp update -n hr-assistant -g rg-hr-prod --min-replicas 0 --max-replicas 0`).
Call the owner and the client contact **at once**. Keep the traces; don't delete evidence. Under the DPDP Rules 2025 the
breach duties start on about 13 May 2027 (until then the IT Act's SPDI Rules apply): the client, as the data
fiduciary, tells the Data Protection Board and the affected people without delay, with a detailed report to the
Board within 72 hours (Rule 7). Our contract: we tell the client within 6 hours of finding it. Not legal
advice: the client's lawyer confirms what applies.

## 9. Routine jobs
| Job | How often | How |
|---|---|---|
| Re-ingest changed policies | when HR updates a policy | python3 -m jobs.worker (M8.04 ingestion queue) |
| Rotate keys | every 90 days, or at once if leaked | `python3 security/rotate.py` steps |
| Review traces with bad feedback | weekly | Langfuse → filter score under 1 → add eval cases |
| Check spend against budget | weekly | Azure Cost Management + budgets report |

## 10. Change log of this runbook
| Date | Who | What changed |
|---|---|---|
| 18 Dec 2026 | Divya Menon | first version |
