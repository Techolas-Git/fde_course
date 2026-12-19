# Integration checklist (tick every line before you call it done)

**Integration:** ______________________  **Owner:** __________  **Date:** __________

## Auth
- [ ] Right auth type chosen and written down (API key / service key / OAuth) and why
- [ ] Scopes: the minimum, each one justified in one line
- [ ] Tokens stored in a credential store or `.env` (in `.gitignore`); none in Git, chats or screenshots
- [ ] Token expiry handled (refresh before expiry, or reinstall path documented)
- [ ] Secret rotation steps written down

## Calls
- [ ] Rate limits known (number per window) and 429 handled with Retry-After / backoff
- [ ] Timeouts set on every HTTP call
- [ ] Pagination followed to the last page
- [ ] Errors logged with enough context to debug (never the token)

## Inbound webhooks
- [ ] Signature verified (HMAC over the raw body) with constant-time compare
- [ ] Timestamp checked (reject older than 5 minutes)
- [ ] Reply in under 3 seconds; slow work done after
- [ ] Test vs production URLs: production in use

## Idempotency
- [ ] Idempotency key chosen (event id) and stored before side effects
- [ ] CRM writes are upserts / find-or-create on a unique property
- [ ] "Already alerted?" check before every notification
- [ ] Proved by replay: same event × 3 → 1 contact, 1 deal, 1 alert

## People
- [ ] Alerts only in working hours; queue the rest
- [ ] Consent recorded; personal data limited to what is needed
- [ ] Runbook: what to do when it breaks, who to call
