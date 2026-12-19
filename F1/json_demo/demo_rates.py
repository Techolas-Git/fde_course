# Instructor demo, F1.08 step: read a saved exchange-rate API response,
# pull out today's rates, and add them to rate_history.json.
# Later F1 units swap the saved file for a live API call (F1.17) and the JSON file for PostgreSQL (F1.16).
#
# Run from anywhere: python3 demo_rates.py
# Reset the history: cp data/rate_history_backup.json data/rate_history.json
import json
from pathlib import Path

HERE = Path(__file__).parent
RESPONSE_FILE = HERE / "data" / "usd_rates_2026-12-01.json"   # then try usd_rates_2026-12-02.json
HISTORY_FILE = HERE / "data" / "rate_history.json"
WATCH = ["INR", "EUR"]
LIMIT = 84.40

# 1. Read the saved API response
with open(RESPONSE_FILE) as f:
    response = json.load(f)

if "rates" not in response:
    print("This doesn't look like a rates response:", response)
else:
    date = response["date"]
    base = response["base"]
    rates = response["rates"]
    print(f"Response for {date}, base {base}: {len(rates)} rates")

    # 2. Pull out today's rates for the currencies we watch
    today = {"date": date, "base": base}
    for code in WATCH:
        today[code] = rates[code]
    print("Today:", today)

    # 3. Load the history (an empty list the very first time)
    if HISTORY_FILE.exists():
        with open(HISTORY_FILE) as f:
            history = json.load(f)
    else:
        history = []

    # 4. Add today, unless this date is already saved
    already_saved = False
    for row in history:
        if row["date"] == date:
            already_saved = True

    if already_saved:
        print(f"{date} is already in the history. Nothing added.")
    else:
        history.append(today)
        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=2)
        print(f"Added {date}. History now has {len(history)} days.")

    # 5. The F1.04 alert rule, now fed by real data
    inr = today["INR"]
    if inr > LIMIT:
        print(f"ALERT: USD->INR {inr} is above your limit of {LIMIT}")
    else:
        print(f"No alert: USD->INR {inr} is at or below {LIMIT}")
