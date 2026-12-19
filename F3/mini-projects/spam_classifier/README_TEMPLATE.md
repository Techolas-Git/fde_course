# SMS spam classifier — <your name>

**What it does:** decides whether an SMS is spam, for a bank's SMS filter. One command: `python3 train.py`.

## Data
- Course Indian-style SMS set (`data/sms_course_india.csv`, made for the course)
- UCI SMS Spam Collection (Almeida & Hidalgo, 2011, CC BY 4.0), if used: <yes/no>
- Exact duplicates removed before splitting: <n>

## Assumptions
- <e.g. "spam" includes promotional messages; OTP and bank alerts are always ham>

## Evals
| | Value |
|---|---|
| Metric(s) and why | precision (real messages wrongly blocked) and recall (spam caught) |
| Cross-validation | 5-fold, stratified, on <n> development messages |
| Models compared | baseline + <model A> + <model B> (see MODEL_COMPARISON.md) |
| Threshold and why | <e.g. 0.70: no real message blocked in CV; recall 0.93> |
| Final test (used once) | precision <x>, recall <y>, confusion matrix below |
| Where it fails | <5 misclassified messages and the pattern you see> |
| Leakage checks | <duplicates dropped before split; TF-IDF inside the pipeline; test set used once> |

## Tests
`python3 -m pytest -q` → <n> passed

## AI use
See AI_USE_LOG.md.
