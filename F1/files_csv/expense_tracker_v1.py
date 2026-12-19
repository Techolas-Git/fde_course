# F1.07 build: expense tracker v1. Add one expense and save it to a CSV file.
# Run from inside files_csv: python3 expense_tracker_v1.py
import csv
from pathlib import Path

FILE = Path("my_expenses.csv")
FIELDS = ["date", "item", "category", "amount"]

is_new = not FILE.exists()                 # do we need to write the header row?

date = input("Date (YYYY-MM-DD): ").strip()
item = input("What did you buy? ").strip()
category = input("Category (food/travel/rent/phone/other): ").strip().lower()
amount = float(input("Amount in ₹: "))

with open(FILE, "a", newline="") as f:     # append, so old expenses stay
    writer = csv.DictWriter(f, fieldnames=FIELDS)
    if is_new:
        writer.writeheader()
    writer.writerow({"date": date, "item": item, "category": category, "amount": amount})

print(f"Saved: {item}, ₹{amount:.2f} ({category})")

with open(FILE, newline="") as f:
    rows = list(csv.DictReader(f))
print(f"{len(rows)} expense(s) in {FILE}")
