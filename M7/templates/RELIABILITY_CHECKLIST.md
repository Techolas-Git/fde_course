# Reliability checklist for an agent (M7.11)

Tick each one, with the file and line where it's done. "Not needed" needs a reason.

**Limits**
- [ ] Step limit per run · [ ] token limit per run · [ ] Rs limit per run (estimated from the last step, checked BEFORE each step)
- [ ] Rs limit per user per day · [ ] Rs limit per app per day + an alert · [ ] spending cap on every API key

**Timeouts**
- [ ] Every tool call · [ ] every model call · [ ] the WHOLE run (each call gets min(its timeout, time left))

**Retries**
- [ ] Only transient errors (timeouts, 429, 5xx) · [ ] at most 2-3 tries · [ ] backoff with jitter
- [ ] Write tools retried only with an idempotency key (safe to repeat)

**When something is down**
- [ ] Circuit breaker on each outside service (opens after N failures, one trial after a pause)
- [ ] A fallback for each: saved results (labelled with their date), a smaller model, or an honest message
- [ ] Loop detector: the same call 3 times -> stop

**Seeing what happened**
- [ ] A trace per run (tool, args, ms, Rs, error) · [ ] errors are shown to the model, never swallowed
- [ ] An alert when error rate or cost jumps

**Evals**
- [ ] Scenarios for outcome AND path AND safety · [ ] run on every change · [ ] a scenario for each outage above
