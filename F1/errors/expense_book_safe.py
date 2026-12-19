# F1.12 build: ExpenseBook that survives a missing or broken file and bad amounts.
# Run: python3 expense_book_safe.py
import json
from pathlib import Path


class Expense:
    def __init__(self, date, item, category, amount):
        if amount <= 0:
            raise ValueError(f"amount must be positive, got {amount}")
        self.date = date
        self.item = item
        self.category = category
        self.amount = amount

    def to_dict(self):
        return {"date": self.date, "item": self.item,
                "category": self.category, "amount": self.amount}


class ExpenseBook:
    def __init__(self, path):
        self.path = Path(path)
        self.expenses = []

    def load(self):
        try:
            with open(self.path) as f:
                rows = json.load(f)
        except FileNotFoundError:
            print(f"No file at {self.path.name} yet. Starting empty.")
            rows = []
        except json.JSONDecodeError:
            print(f"{self.path.name} is broken. Starting empty; fix or delete it.")
            rows = []
        self.expenses = []
        for row in rows:
            self.expenses.append(Expense(row["date"], row["item"],
                                         row["category"], row["amount"]))

    def add(self, expense):
        self.expenses.append(expense)

    def total(self):
        total = 0
        for e in self.expenses:
            total += e.amount
        return total


if __name__ == "__main__":
    for name in ["expenses.json", "missing.json", "broken.json"]:
        book = ExpenseBook(Path(__file__).parent / "data" / name)
        book.load()
        print(f"  {name}: {len(book.expenses)} expenses, total ₹{book.total()}")

    try:
        Expense("2026-12-08", "Refund?", "other", -100)
    except ValueError as e:
        print("Not added:", e)
