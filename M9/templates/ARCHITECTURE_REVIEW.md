# Architecture and plan review (M9.05)

## 1. The picture
One diagram: users -> app -> agents (each with its job) -> tools (MCP to the partner's system) -> the M8 pieces (gateway, guardrails, tracing, evals in CI, cost).

## 2. Agents
| Agent | Its one job | Tools it may call | What a person approves |
|---|---|---|---|

## 3. Decisions (with the option you rejected and why)
| Decision | Chosen | Rejected | Why (cost, quality, latency, risk) |
|---|---|---|---|

## 4. How each signed metric will be measured
| Metric | Where the number comes from | Which golden cases test it |
|---|---|---|

## 5. Risks
| Risk | Likelihood | What we'll do |
|---|---|---|

## 6. Sprint plan (owners)
| Sprint | Goal | Owner(s) | Done when |
|---|---|---|---|
| 1 | Walking skeleton: repo, CI + eval gate, partner system via MCP, one thin request end to end, deployed | | check_skeleton.py 8/8 + live /ready |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | Freeze; cost model; status update 2 | | |
