# F1.08 · The entry point. It asks the questions and prints the totals;
# reading and writing the file lives in storage.py.
# Run from inside modules/tracker_split: python3 main.py
import storage


def totals_by_category(expenses):
    totals = {}
    for e in expenses:
        totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]
    return totals


def main():
    expenses = storage.load_expenses()
    print(f"Loaded {len(expenses)} expense(s).")

    if input("Add an expense? (y/n) ").strip().lower() == "y":
        expenses.append({
            "date": input("Date (YYYY-MM-DD): ").strip(),
            "item": input("What did you buy? ").strip(),
            "category": input("Category: ").strip().lower(),
            "amount": float(input("Amount in ₹: ")),
        })
        storage.save_expenses(expenses)
        print("Saved.")

    print("\nTotals by category")
    totals = totals_by_category(expenses)
    for category, total in sorted(totals.items()):
        print(f"  {category:<8} ₹{total:>9.2f}")
    print(f"  {'ALL':<8} ₹{sum(totals.values()):>9.2f}")


if __name__ == "__main__":
    main()
