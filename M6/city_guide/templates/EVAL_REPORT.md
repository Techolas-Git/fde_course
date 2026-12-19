# Evaluation report: [system name]
System version: [git commit or tag] · Golden dataset: [name v1.0, N questions, signed off by (expert)] · Judge: [course judge / DeepEval + model, agreement with human labels x/20]

> One to two pages. eval/report.py fills the numbers in from a run; the sentences are yours. Delete these notes before you send it.

## 1. What we tested and how
[One paragraph: questions asked as which users, what each answer was scored on, what "pass" means.]

## 2. Results against the agreed thresholds
Success metric agreed with the client: [word for word]

| Measure | Target | Result | Pass? |
|---|---|---|---|
| Correct answer with a correct citation | [>= x%] | [ ] | [ ] |
| Refused when it should | [100%] | [ ] | [ ] |
| Faithfulness | [>= 0.95] | [ ] | [ ] |
| Answer time, 9 in 10 questions (p90) | [<= x s] | [measured in the live app] | [ ] |
| Cost per question | [<= Rs x] | [ ] | [ ] |

[Two plain sentences: is it good enough to use, and for what?]

## 3. What still fails
| Failure bucket | Count | What we will try |
|---|---|---|

Examples: [2-4 real failures: question -> answer -> why it failed]

## 4. What we changed
[One line per change: what, why, the before/after number from compare.py; anything a change broke.]

## 5. Known limits
[What it gets wrong and why; what users should not rely on it for.]

## 6. Cost
[Rs per question, Rs per month at expected use; Rs per evaluation run.]
