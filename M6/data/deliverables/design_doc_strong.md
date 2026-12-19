# Design doc: Kochi travel guide for Kaayal Trails
Version 1.0 · Author: Anjali M. · Reviewer: Reshma Varghese (founder) · Status: signed off

## 1. Problem and success metric
Kaayal Trails' team answers about 40 calls a day from travelling families, mostly about timings, distance and cost. Travellers ask on their phones, often with poor signal. **Success (agreed on the discovery call):** 8 in 10 real traveller questions answered correctly with a source, every unanswerable question refused, answers within 5 seconds on a phone. Checked on the golden dataset before demo day.

## 2. How it works
```
Traveller (phone, WhatsApp-style chat)
   -> translate Manglish / Hindi to English search words
   -> filters from the question (area; season if they say a month)
   -> hybrid search (keyword + meaning) over our sources -> rerank top 20 -> keep 3
   -> short answer (max 45 words) with a citation and "last updated" date, or an honest "I don't know"
```
Ingestion runs weekly: sources are split by section (one place or topic per chunk), with category, area, season, source URL and last-updated date kept on every chunk.

## 3. Data sources
| Source | What | Licence / permission | Updated |
|---|---|---|---|
| State tourism site | timings, fees | site terms: quote facts, link back | checked weekly |
| Wikivoyage Kochi page | areas, transport | CC BY-SA 4.0: attribute and share alike | monthly |
| Kaayal Trails team notes | family tips, mistakes | owned by Kaayal Trails, used with permission | when the team edits |
Every answer shows its source and date, so a traveller can see where a timing came from.

## 4. Retrieval choices, with the numbers
Measured on 20 real traveller questions with the right section marked (top 3 results):

| Chunks | Search | Rerank | Found the right section |
|---|---|---|---|
| fixed size | hybrid | no | 18 of 20 |
| by section | meaning only | no | 18 of 20 |
| by section | hybrid | yes | **19 of 20** (+21 ms) |

We chunk **by section** and use **hybrid search with reranking**: it finds the right section for 19 of 20 questions, and the reranker adds about 21 ms, well inside the 5-second budget. Reranking fixed-size chunks made things worse (13 of 20), so we don't.

## 5. How we will evaluate
A golden dataset of about 50 questions (easy, hard, multi-step, Manglish, Hindi, unanswerable, tricky), checked with a local guide. Thresholds come straight from the success metric above: ≥ 80% correct with a correct citation, 100% of unanswerable questions refused, 9 in 10 answers within 5 s, under Rs 0.05 per question. We re-run it after every change and before every release.

## 6. Risks
- **Stale timings** (a wrong ferry time once cost a bad review): weekly re-ingest, "last updated" on every answer, monsoon changes flagged.
- **Wrong answers:** refuse when the evidence is weak; citation check before sending.
- **Licences:** attribution on every answer; no copying of whole pages.
- **Poor signal:** short answers, progress messages, cached repeat searches.

## 7. Cost per month
About **Rs 410** at 300 questions a day (answering Rs 184, small extra calls Rs 38, embeddings Rs 1, four evaluation runs Rs 188), plus hosting on a free tier. At 600 questions a day with an Rs 800 server: about Rs 1,430.
