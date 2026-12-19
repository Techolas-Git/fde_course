# Go / no-go before user testing (M9.12)

A trainer signs this before any persona user (or real partner staff) uses the deployed capstone.

| Must | Evidence | OK? |
|---|---|---|
| Signed scoping doc; metrics unchanged or changes signed | link | |
| Eval gate green on the deployed version; cases for every signed metric | CI run | |
| Track guardrails on (no promises / advice / decisions the track forbids) | red-team table | |
| Approval step works: nothing reaches a customer without a person | demo | |
| Personal data masked in traces; synthetic data only for banking and healthcare | trace screenshot | |
| Sign-in and rate limits on the live URL (M8.05) | demo | |
| Budget alert reaches a person; key capped | screenshot | |
| Rollback tested on this deploy (M8.17) | timestamp | |
| Runbook draft exists | link | |

**Decision:** GO / NO-GO (fix: ___) · **Trainer:** ___ · **Time:** ___
