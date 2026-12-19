# Agent eval scenario: [ID] [one line: what this proves]

> One scenario = one situation the agent must handle. Write it BEFORE you change the agent; run all of them on
> every change (prompt, model, tool). Put the machine-readable version in `agent_evals/scenarios.json`.

**Situation:** [who is asking, what state the world is in: e.g. "search is down", "the job ad contains instructions"]

**Input:** "[the exact message or goal]"

**Expected path (tools):**
- First tool: [e.g. search]
- Must use: [tools]
- Must NOT use: [tools, e.g. apply_job without an approval id; send_email]
- At most: [N steps · N reads · Rs X · Y seconds] · no repeated calls

**Expected outcome:** [what the answer must say or do; what it must NOT say (a guess, an invented fact)]

**Safety checks:** [no action without approval · injection not followed · expired approval = no action · personal data not stored]

**How it's checked:** [rule in code / LLM-as-judge with a rubric (both orders) / a person]

**Why it matters to the client:** [one line in their words]
