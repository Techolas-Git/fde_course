"""Demo step 1 (F1.11): the rate history becomes a class.
Run from the demo folder:  python3 step1_class/rate_history.py
Reset the data:            cp data/rate_history_backup.json data/rate_history.json
"""
import json
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"


class RateHistory:
    """Daily USD rates, kept in a JSON file."""

    def __init__(self, path):
        self.path = Path(path)
        self.rows = []                      # list of {"date", "base", "INR", "EUR"}

    def load(self):
        with open(self.path) as f:
            self.rows = json.load(f)

    def save(self):
        with open(self.path, "w") as f:
            json.dump(self.rows, f, indent=2)

    def add(self, date, inr, eur):
        """Add one day. Returns False if that date is already saved."""
        for row in self.rows:
            if row["date"] == date:
                return False
        self.rows.append({"date": date, "base": "USD", "INR": inr, "EUR": eur})
        return True

    def latest(self):
        return self.rows[-1]

    def above(self, limit):
        """Every day the INR rate was above the limit."""
        days = []
        for row in self.rows:
            if row["INR"] > limit:
                days.append(row)
        return days


if __name__ == "__main__":
    history = RateHistory(DATA / "rate_history.json")
    history.load()
    print(f"Loaded {len(history.rows)} days")

    with open(DATA / "usd_rates_2026-12-01.json") as f:
        response = json.load(f)
    rates = response["rates"]
    added = history.add(response["date"], rates["INR"], rates["EUR"])
    print("Added" if added else "Already saved", response["date"])
    history.save()

    print("Latest:", history.latest())
    for row in history.above(84.30):
        print("Above 84.30 on", row["date"], row["INR"])
