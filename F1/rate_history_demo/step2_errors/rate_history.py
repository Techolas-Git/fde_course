"""Demo step 2 (F1.12): RateHistory survives a missing or broken file and refuses bad rates.
Run from the demo folder:  python3 step2_errors/rate_history.py
"""
import json
from pathlib import Path

DATA = Path(__file__).parent.parent / "data"


class RateHistory:
    """Daily USD rates, kept in a JSON file."""

    def __init__(self, path):
        self.path = Path(path)
        self.rows = []

    def load(self):
        """Load the file. A missing or broken file means an empty history, not a crash."""
        try:
            with open(self.path) as f:
                self.rows = json.load(f)
        except FileNotFoundError:
            print(f"No history at {self.path.name} yet. Starting empty.")
            self.rows = []
        except json.JSONDecodeError as e:
            print(f"{self.path.name} is not valid JSON ({e}). Starting empty.")
            self.rows = []

    def save(self):
        with open(self.path, "w") as f:
            json.dump(self.rows, f, indent=2)

    def add(self, date, inr, eur):
        """Add one day. Returns False if that date is already saved."""
        if inr <= 0 or eur <= 0:
            raise ValueError(f"rates must be positive, got INR={inr} EUR={eur}")
        for row in self.rows:
            if row["date"] == date:
                return False
        self.rows.append({"date": date, "base": "USD", "INR": inr, "EUR": eur})
        return True

    def latest(self):
        if not self.rows:
            return None
        return self.rows[-1]

    def above(self, limit):
        days = []
        for row in self.rows:
            if row["INR"] > limit:
                days.append(row)
        return days


if __name__ == "__main__":
    for name in ["rate_history.json", "missing.json", "broken_history.json"]:
        history = RateHistory(DATA / name)
        history.load()
        print(f"  {name}: {len(history.rows)} days, latest = {history.latest()}")

    try:
        history.add("2026-12-02", -84.31, 0.9398)
    except ValueError as e:
        print("Refused:", e)
