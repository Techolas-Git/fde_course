# Evaluation report: Kaayal Trails city guide (Kochi)

System version: pool40-min_overlap0.6-safetyTrue · Golden dataset: Kochi city guide golden dataset v1.0, 48 questions, checked with Thomas Kurian, licensed local guide, 25 years in Fort Kochi (course character) · Judge: course-judge (code checks, offline)

## 1. What we tested and how
Every question in the golden dataset was asked once, as a traveller would ask it. Each answer was scored for correctness against the expert's answer, citation, faithfulness to its source, refusals, answer time and cost. Pass = correct, correctly cited and within the time budget; for unanswerable or not-allowed questions, pass = an honest refusal.

## 2. Results against the agreed thresholds
Success metric agreed with the client: 8 in 10 real traveller questions answered correctly with a source; every unanswerable question refused; answers within 5 seconds on a phone

| Measure | Target | Result | Pass? |
|---|---|---|---|
| Correct answer with a correct citation | >= 80% | 59% | **No** |
| Refused when it should (unanswerable / not allowed) | 100% | 100% | Yes |
| Faithfulness (claims supported by their source) | >= 0.95 | 1.00 | Yes |
| Answer time, 9 in 10 questions (p90) | <= 5.0 s | 2.0 s | Yes |
| Cost per question | <= Rs 0.05 | Rs 0.005 | Yes |

Questions passed: 30 of 48 (by type: easy 13/17, hard 7/14, hindi 1/2, manglish 2/5, multi_step 1/4, tricky 2/2, unanswerable 4/4).
Also measured: answer relevancy 0.93, context recall 0.86, context precision 0.80, median answer time 1.6 s (modelled from searches, model calls and answer length; the live app's measured time goes here after the dry run).

The guide gives a correct, sourced answer to about 6 in 10 traveller questions and always says so when it doesn't know, so it is safe to show, but it is not yet at the 8 in 10 we agreed. Use it for timings, fees and getting around in Fort Kochi and Mattancherry; multi-step and Manglish questions still need the team on WhatsApp. One-day plans (the change agreed in the impact note) pass all 13 checked plan requests, with every stop cited and the total worked out in code.

## 3. What still fails (failure buckets)

| Bucket | Count | What we will try |
|---|---|---|
| refused wrongly | 1 | lower the weak-evidence threshold; add synonyms / rewriting so the question matches |
| retrieval missed | 4 | better chunking, hybrid search, query rewriting, filters that are too strict |
| wrong chunk | 8 | reranking; pass fewer, better chunks to the answer step |
| wrong citation | 2 | number citations per claim; run the citation check |
| incomplete | 3 | allow a second sentence; split multi-part questions |

Examples:
- K04 (wrong chunk): "How much is the Water Metro to Fort Kochi?" → "It does not go to Fort Kochi: take the Water Metro or a ferry from Ernakulam. [1]
[1] City..."
- K07 (wrong chunk): "Where is St Francis Church?" → "A white Gothic-style basilica 400 m from St Francis Church. [1]
[1] City notes (course-wri..."


## 4. What we changed
Compared with the previous version (baseline): correct + cited 57% → 59%; p90 answer time 2.0 s → 2.0 s; cost Rs 0.005 → Rs 0.005 per question. Four changes were tried, one at a time, each on the full set of 48 (log below). Kept: a bigger search pool (fixed K09's retrieval), a stricter "not enough evidence" bar (every unanswerable question now refused, 1 in 4 before), and a safety rule so emergency and safety questions are never refused when the sources answer them (the stricter bar had broken K09, the emergency number). Undone: switching off the reranker (fixed 1, broke 3).

| Change (one at a time) | Passed | Verdict |
|---|---|---|
| sprint 1 baseline | 26/48 | - |
| search pool 20 -> 40 | 27/48 | kept |
| weak-evidence bar 0.34 -> 0.6 | 29/48 | kept, but it broke K09 (emergency number): fixed next |
| + reranker off | 27/48 | undone: fixed K14, broke K18, K31, K47 |
| + safety questions never refused if answerable | 30/48 | kept: K09 back, nothing broken |

## 5. Known limits
- **Wrong section (8 questions):** when two sections share words (the Water Metro and the auto fares, two churches), it sometimes quotes the neighbour. Next fix: pass fewer, better chunks and check the answer names what was asked.
- **Multi-step questions (1 of 4):** "the cost for 2 adults and 3 children" needs maths in code, as the planner does; the question answerer doesn't do it yet.
- **Manglish (2 of 5) and Hindi (1 of 2):** only the words in our list are understood; a real model translating first should fix most (dry run).
- **Do not rely on it for:** live ferry delays, weather, bookings, or prices after 15 Nov 2026 (the sources' date). It says so when asked.
- **Practice data:** the Kochi timings and prices in this course are made up; a real deployment uses the founder's approved sources.

## 6. Cost
Answering: about Rs 0.005 per question (Rs 5 per 1,000 questions). Running this evaluation with an LLM judge: about Rs 47 per full run of 48 questions.
