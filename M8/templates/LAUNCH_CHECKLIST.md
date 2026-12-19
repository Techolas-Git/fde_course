# Launch checklist (M8.18): go or no-go

Tick only what you can SHOW (a screenshot, a command's output, a link). `python3 launch/check_launch.py` checks
the items marked (auto). One unticked **must** = no launch.

## Must
- [ ] (auto) Guardrails on in prod (`GUARDRAILS=1`; the app refuses to start without it)
- [ ] (auto) Evals green on the release candidate (`python3 evals/run_ci.py`), no unexplained new failures
- [ ] (auto) Red-team: all 50 attacks run; attack success rate 0 on the must-not categories (cross-user leak, PII)
- [ ] (auto) Personal data masked in logs and traces (`pii/redact.py` used by the tracer)
- [ ] (auto) Rate limits and a daily spend cap per user are set
- [ ] (auto) Runbook has every section filled (no `<…>` left)
- [ ] (auto) Consent notice written, in English and the users' language, and shown before first use
- [ ] Rollback drill done on the lab resource group in the last 14 days (timeline attached)
- [ ] Budget alerts set on the Azure subscription and on the model provider's key
- [ ] The client has agreed the launch date, the users and what "good" means (success metric from M6.05)

## Should
- [ ] Feedback button wired to traces (M8.12)
- [ ] A named person reads bad-feedback traces weekly
- [ ] Users told how to reach a human ("Please ask HR")
- [ ] Teardown script tested

## Decision
| | |
|---|---|
| Decision | GO / NO-GO |
| Decided by | `<owner>` with `<client contact>` |
| Date | `<date>` |
| Open risks we accept | `<list, each with an owner>` |
