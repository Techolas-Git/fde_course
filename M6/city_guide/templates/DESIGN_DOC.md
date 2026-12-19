# Design doc: [project name] for [client]
Version [1.0] · Author: [you] · Reviewer: [client name, role] · Status: [draft / signed off on (date)]

> Two pages at most (about 900 words). Written for the client, not for engineers. Delete these notes before you send it.

## 1. Problem and success metric
[Two or three sentences: who has the problem, what it costs them now.]
**Success (agreed on the discovery call):** [the metric, word for word: a number, a test set, a check date].

## 2. How it works
```
[user] -> [step] -> [step] -> [step] -> [short answer with a source, or "I don't know"]
```
[One or two sentences on ingestion: how often, what metadata each chunk keeps.]

## 3. Data sources
| Source | What it covers | Licence / permission | How often updated |
|---|---|---|---|
| [source] | [topics] | [licence or "owned by client, used with permission"] | [weekly / monthly] |

## 4. Retrieval choices, with the numbers
Measured on [N] real questions with the right section marked (top [k] results):

| Chunks | Search | Rerank | Found the right section |
|---|---|---|---|
| [ ] | [ ] | [ ] | [x of N] |

[Two sentences: what you chose, the number that justifies it, what it costs (time or money).]

## 5. How we will evaluate
[Golden dataset: size, question types, checked by which expert.] Thresholds from the success metric: [>= x% correct with a correct citation; every unanswerable question refused; 9 in 10 answers within [s] seconds; under Rs [x] per question]. Re-run after every change and before every release.

## 6. Risks
- **[Risk]:** [what you do about it].
- **[Risk]:** [what you do about it].

## 7. Cost per month
About **Rs [total]** at [N] questions a day ([answering Rs x], [evaluation runs Rs x], [hosting Rs x]). At [2x usage]: about Rs [total].

## Change log
| Version | Date | Change | Why | Impact |
|---|---|---|---|---|
| 1.0 | [date] | signed off | - | - |
