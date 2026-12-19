# F1.07 · Reading a CSV file with the csv module
# Run from inside files_csv: python3 csv_demo.py
import csv

with open("data/expenses.csv", newline="") as f:
    reader = csv.reader(f)
    header = next(reader)                  # the first row is the column names
    print("Columns:", header)
    for row in reader:
        print(row)                         # every value is a string!

print()
total = 0
with open("data/expenses.csv", newline="") as f:
    for row in csv.DictReader(f):          # each row becomes a dictionary
        amount = float(row["amount"])      # convert text to a number before adding
        total = total + amount
        print(f"{row['date']}  {row['item']:<26} ₹{amount:>8.2f}")
print(f"{'Total':<38} ₹{total:>8.2f}")
