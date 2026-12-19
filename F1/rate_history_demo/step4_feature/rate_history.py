"""Demo step 4 (F1.14): the feature branch. Adds average_last(days) for the PR the class reviews.
Run the tests from this folder:  pytest -v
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

    def average_last(self, days=7):
        """Average INR rate over the last `days` saved days (fewer if we have fewer)."""
        if days <= 0:
            raise ValueError("days must be at least 1")
        recent = self.rows[-days:]
        if not recent:
            return None
        total = 0
        for row in recent:
            total += row["INR"]
        return round(total / len(recent), 2)

    def above(self, limit):
        days = []
        for row in self.rows:
            if row["INR"] > limit:
                days.append(row)
        return days


if __name__ == "__main__":
    history = RateHistory(DATA / "rate_history.json")
    history.load()
    print(f"{len(history.rows)} days saved")
    print("Average of last 7 days:", history.average_last(7))
    print("Average of last 3 days:", history.average_last(3))
    latest = history.latest()["INR"]
    if latest > history.average_last(7):
        print(f"Today's {latest} is above the 7-day average")
