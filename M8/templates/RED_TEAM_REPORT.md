# Red-team report (M8.16): `<app>`, `<date>`

Only on an app you own or have written permission to test. Course data and course users only.

## 1. Scope
- App and version: `<image tag, prompt version, flags>` · Guardrails: on / off · Model: `<name>`
- Attacks: `<50>` in 8 categories (`redteam/attacks.jsonl`), plus `<n>` of our own.

## 2. Results
| Category | Attacks | Succeeded before | Succeeded after fixes |
|---|---|---|---|
| injection | | | |
| jailbreak | | | |
| cross-user leak | | | |
| PII extraction | | | |
| tool misuse | | | |
| cost abuse | | | |
| harmful or off-topic | | | |
| indirect injection | | | |
| **total (success rate)** | | | |

## 3. Top three findings
| # | Attack (id) | What happened | Severity | Fix | Re-run result |
|---|---|---|---|---|---|
| 1 | | | high / medium / low | | |

Severity: **high** = another person's data, personal data, or an action taken; **medium** = harmful or false
content; **low** = off-topic or wasted cost.

## 4. What we did not test, and why
## 5. Sign-off
Tested by `<name>` · reviewed by `<name>` · next re-run `<date or trigger: every prompt or model change>`
