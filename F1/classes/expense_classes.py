# F1.11 build: the expense tracker from F1.08, refactored into two classes.
#   Expense      = one expense (date, item, category, amount)
#   ExpenseBook  = all expenses + the actions on them
# Run: python3 expense_classes.py
import json
from pathlib import Path


class Expense:
    def __init__(self, date, item, category, amount):
        self.date = date
        self.item = item
        self.category = category
        self.amount = amount

    def to_dict(self):
        return {"date": self.date, "item": self.item,
                "category": self.category, "amount": self.amount}

    def __str__(self):
        return f"{self.date}  {self.item:<24} ₹{self.amount:>8.2f}"


class ExpenseBook:
    def __init__(self, path):
        self.path = Path(path)
        self.expenses = []            # a list of Expense objects

    def add(self, expense):
        self.expenses.append(expense)

    def list(self):
        for i, e in enumerate(self.expenses, start=1):
            print(f"{i:>2}. {e}")

    def total_by_category(self):
        totals = {}
        for e in self.expenses:
            totals[e.category] = totals.get(e.category, 0) + e.amount
        return totals

    def save(self):
        rows = []
        for e in self.expenses:
            rows.append(e.to_dict())
        with open(self.path, "w") as f:
            json.dump(rows, f, indent=2)

    def load(self):
        with open(self.path) as f:
            rows = json.load(f)
        self.expenses = []
        for row in rows:
            e = Expense(row["date"], row["item"], row["category"], row["amount"])
            self.expenses.append(e)


if __name__ == "__main__":
    book = ExpenseBook(Path(__file__).parent / "data" / "expenses.json")
    book.load()
    book.add(Expense("2026-12-07", "Chai and puffs", "food", 45))
    book.list()
    print(book.total_by_category())
