# Handover: Kochi travel guide
For: the Kaayal Trails operations lead · Version 1.0 · Live link: [link] · Repository: [link]

## 1. Run it and deploy it
The guide runs on [host] (free tier, auto-sleeps after 15 minutes: open the link 5 minutes before a demo). To deploy a change: push to `main`; the host rebuilds in about 3 minutes. Keys live in the host's settings, never in the code. Spending cap on the model account: Rs 1,000 a month.

## 2. Add or update a source
1. Put the new or changed page in `data/sources/` (one file per place or topic, with its URL, licence and date in `manifest.json`).
2. Run `python3 ingest.py`. It takes about 1 minute and replaces the old chunks for that file only.
3. Ask two questions about the change in the app and check the source and date shown.
Re-ingest every Monday, and at once when a ferry or monsoon timing changes.

## 3. Check it still works (the evaluation)
Run `python3 scoreboard.py`. It asks the 48 golden questions and prints PASS/FAIL against the targets we agreed: 8 in 10 correct with a source, every unanswerable question refused, 9 in 10 answers within 5 s, under Rs 0.05 per question. If a line says FAIL after a change, undo the change. To add a question travellers keep asking, add it to `golden.json` with the answer and source, and ask the local guide to check it.

## 4. What to watch
- Cost: the model account's usage page, weekly (expect about Rs 400 a month).
- Answers marked thumbs-down in the log: read them every Friday; most are a missing or stale source.
- Stale sources: the app warns when a source is more than 60 days old.

## 5. Known limits
It does not book anything. It does not know the current weather or live ferry delays. Malayalam replies come after the demo. Plans have 3 stops.

## 6. Who to ask
Code: Anjali M. (until 31 March). Sources and expected answers: the Kaayal Trails team lead.
