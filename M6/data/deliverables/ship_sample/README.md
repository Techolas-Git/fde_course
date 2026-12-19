# Kochi city guide (Kaayal Trails)

A phone-friendly travel guide for Kochi: travellers ask about timings, fees and getting around, or ask for a one-day plan, and every answer cites its source. English and Hindi (in English letters); Malayalam replies in release 2.

**Live link:** https://kochi-guide.example.in · **Demo video (2 min):** https://example.in/demo-video · **PR:** https://github.com/[org]/[repo]/pull/[n]

## Try it
- "Is the ferry running at 4 pm?" · "Kathakali kids-nu ticket ethra?" · "Friday, 2 adults, budget Rs 1,500, history and food"

## Evals
Golden dataset v1.0 (48 questions, checked with a licensed local guide) + 13 golden plan requests. Full method and failures: [evaluation report](docs/EVAL_REPORT.md).

| Measure | Target | Result |
|---|---|---|
| Correct answer with a correct citation | >= 80% | 59% (not yet) |
| Unanswerable questions refused | 100% | 100% |
| One-day plans that pass every check | - | 13 of 13 |
| Answer time, 9 in 10 questions | <= 5 s | 2.0 s (modelled; live: [measured]) |
| Cost per question | <= Rs 0.05 | Rs 0.005 |

## How it works
Approved sources -> chunks by section with metadata -> hybrid search + rerank -> a short answer with sources. Plans: one search per stop, opening days and prices checked in code. Design: [design doc v1.1](docs/DESIGN_DOC.md). Running it: [handover doc](docs/HANDOVER_DOC.md).

## Run it yourself
```
pip install -r requirements.txt
cp .env.example .env          # add your key; set SPEND_CAP_RS and RATE_LIMIT_PER_MIN
uvicorn city_guide.app:app --port 8000
python3 city_guide/scoreboard.py --guide my_guide     # re-run the evaluation
```

## Limits
No bookings, live delays or weather. Prices and timings are as of the sources' "last updated" date. Course practice data: the timings and prices are made up.

AI tools used: see [AI_USE_LOG.md](AI_USE_LOG.md).
