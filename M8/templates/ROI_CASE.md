# ROI case: [project] for [client] (M8.10)

One page, for someone who signs cheques. Every number has a source or says "assumption".

## 1. The problem in their words
[e.g. "HR answers about 600 policy questions a month by email and phone; each takes about 6 minutes."]

## 2. What it costs to run (per month)
| Line | Rs | Source |
|---|---|---|
| Model calls | | gateway spend log x expected questions |
| Hosting | | deploy/cost_estimate.py, prices dated |
| Tracing | | Langfuse plan, dated |
| Buffer (20%) | | |
| **Total** | | templates/COST_MODEL.xlsx |

## 3. What it saves (per month)
| Input | Value | Source |
|---|---|---|
| Questions that reach HR | | counted for 2 weeks / assumption |
| Minutes each | | |
| HR time cost per hour | | finance |
| Share answered without HR | | evals now; the pilot later |
| **Hours saved / Rs saved** | | |

## 4. Payback
Setup cost Rs [ ] ÷ net saving Rs [ ] a month = [ ] months.

## 5. What would make this wrong
- [the biggest assumption, and how we'll check it in the pilot]
- [a cost that grows faster than users, e.g. tracing above the free tier]

## 6. Not in the numbers
[faster answers at 9 pm; consistent answers; HR time moved to harder work. Say these, but don't put a rupee value on them unless the client gives you one.]
