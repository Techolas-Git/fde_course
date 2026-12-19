# F1.08 build: expense tracker v2. Saves to JSON and prints totals by category.
# Run from inside json_demo: python3 expense_tracker_v2.py
import json
from pathlib import Path

FILE = Path("expenses.json")

if FILE.exists():
    with open(FILE) as f:
        expenses = json.load(f)          # a list of dictionaries
else:
    expenses = []
print(f"Loaded {len(expenses)} expense(s).")

answer = input("Add an expense? (y/n) ").strip().lower()
if answer == "y":
    expense = {
        "date": input("Date (YYYY-MM-DD): ").strip(),
        "item": input("What did you buy? ").strip(),
        "category": input("Category: ").strip().lower(),
        "amount": float(input("Amount in ₹: ")),
    }
    expenses.append(expense)
    with open(FILE, "w") as f:
        json.dump(expenses, f, indent=2)
    print("Saved.")

totals = {}
for e in expenses:
    category = e["category"]
    totals[category] = totals.get(category, 0) + e["amount"]   # .get avoids KeyError

print("\nTotals by category")
for category, total in sorted(totals.items()):
    print(f"  {category:<8} ₹{total:>9.2f}")
print(f"  {'ALL':<8} ₹{sum(totals.values()):>9.2f}")
