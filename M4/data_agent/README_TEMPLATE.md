# Kayal Mart data analyst agent · <your name>

## What it does
One paragraph a shop owner would understand.

## How to run
```
sudo -u postgres psql -f data_agent/setup_kayal.sql
sudo -u postgres psql -d kayal -f data_agent/readonly_user.sql
LLM_PROVIDER=claude python3 data_agent/agent.py "Which branch sold the most in December 2025?"
```

## Safety (the 4 layers, and the test that proves each)
| Layer | What | Test |
|---|---|---|
| 1 | read-only database user | |
| 2 | SELECT-only check | |
| 3 | 50-row limit, 3 s timeout | |
| 4 | every query logged and shown | |

## Evals
| # | Question | Result | Steps | Note |
|---|---|---|---|---|
Score: _/10 on <model>, <date>. Cost for the 10 questions: ₹_.

## Assumptions
- ...

## Known limits
- ...

## AI use
See AI_USE_LOG.md. Parts I wrote myself: ... Parts Claude Code wrote that I reviewed and changed: ...
