"""Model choice lab (M4.05): which model should the booking assistant use?

Sends 10 booking-style messages (5 English, 5 Malayalam) to each model and records
tokens, ₹, seconds and the reply. YOU then score quality 1–5 in the CSV, because
"is this a good booking reply?" needs a human the first time.

    python3 model_choice_lab/run_lab.py --providers fake
    python3 model_choice_lab/run_lab.py --providers claude,openai,gemini
"""
import argparse
import csv
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from llm import Message, get_client, with_retries
from llm.pricing import cost_inr, rupees

SYSTEM = ("You take table bookings for a restaurant in Kochi. Reply in the customer's language, in 1–2 sentences. "
          "Ask for any missing detail: date, time, number of people, name. Never confirm a booking yourself; "
          "say you will check availability.")

ap = argparse.ArgumentParser()
ap.add_argument("--providers", default="fake")
a = ap.parse_args()
msgs = [json.loads(l) for l in open(os.path.join(HERE, "booking_messages.jsonl"), encoding="utf-8") if l.strip()]
rows = [["provider", "model", "id", "lang", "input_tokens", "output_tokens", "cost_inr", "seconds", "reply", "quality_1_to_5"]]
print(f"{'model':24}{'lang':>5}{'avg in':>8}{'avg out':>8}{'₹ per 1,000 msgs':>18}{'median s':>10}")
for p in a.providers.split(","):
    llm = get_client(p.strip(), **({"first_token_delay": 0.02, "per_token_delay": 0} if p.strip() == "fake" else {}))
    by_lang = {"en": [], "ml": []}
    for m in msgs:
        r = with_retries(lambda: llm.chat([Message("user", m["text"])], system=SYSTEM, temperature=0), log=lambda *_: None)
        c = cost_inr(r.model, r.input_tokens, r.output_tokens)
        by_lang[m["lang"]].append((r.input_tokens, r.output_tokens, c, r.seconds))
        rows.append([p, r.model, m["id"], m["lang"], r.input_tokens, r.output_tokens, round(c, 6), r.seconds, r.text, ""])
    for lang, xs in by_lang.items():
        print(f"{llm.model:24}{lang:>5}{statistics.mean(x[0] for x in xs):>8.0f}{statistics.mean(x[1] for x in xs):>8.0f}"
              f"{rupees(1000 * statistics.mean(x[2] for x in xs)):>18}{statistics.median(x[3] for x in xs):>10.2f}")
with open(os.path.join(HERE, "lab_results.csv"), "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(rows)
print("\nNow open model_choice_lab/lab_results.csv, score each reply 1–5, and write your recommendation.")
