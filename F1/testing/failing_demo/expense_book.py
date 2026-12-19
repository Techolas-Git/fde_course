"""Expense tracker v3: classes + error handling. Tested by test_expense_book.py."""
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

    def add(self, expense):
        self.expenses.append(expense)

    def total(self):
        total = 0
        for e in self.expenses:
            total += e.amount
        return total

    def total_by_category(self):
        totals = {}
        for e in self.expenses:
            totals[e.category] = e.amount          # BUG on purpose: replaces instead of adding
        return totals

    def save(self):
        rows = []
        for e in self.expenses:
            rows.append(e.to_dict())
        with open(self.path, "w") as f:
            json.dump(rows, f, indent=2)

    def load(self):
        try:
            with open(self.path) as f:
                rows = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            rows = []
        self.expenses = []
        for row in rows:
            self.expenses.append(Expense(row["date"], row["item"],
                                         row["category"], row["amount"]))
