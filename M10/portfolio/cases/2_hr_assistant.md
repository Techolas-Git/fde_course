# HR policy assistant: live for 12 real users

*Production launch, M8 · my own launch to real users (people outside the class who agreed to try it).*

## The customer and the problem
New employees at small offices ask the same HR questions (leave, reimbursements, notice period) and wait days for answers buried in PDFs.

## Constraints
Real users, so consent before first use, no personal data asked for, and names never in traces. A budget alert before the first deploy; capped keys.

## What I did and why
Took my RAG assistant to production with sign-in, rate limits, guardrails, masked tracing and evals in CI, because a demo that works on my laptop isn't a product. I wrote a runbook and practised a rollback before launch day.

## Outcome
12 users in 2 weeks asked 41 questions; 46 of 50 golden questions answered correctly; p95 latency 2.3 s; rollback tested in 40 seconds. Two users stopped using it, and the adoption report says why.

## My part
All of it, with a classmate reviewing my pull requests.

## What I'd do next
Add the leave balance from the HR system, so the most common question gets a personal answer.

Evidence: [repo](https://github.com/arjun-example/hr-assistant) · [adoption report](https://example.com/adoption)
