# F1.08 · Expense tracker split in two. This module only reads and writes the file.
import json
from pathlib import Path

FILE = Path(__file__).parent / "expenses.json"


def load_expenses():
    """Return the saved list of expenses, or [] if there is no file yet."""
    if not FILE.exists():
        return []
    with open(FILE) as f:
        return json.load(f)


def save_expenses(expenses):
    """Write the whole list back to the file."""
    with open(FILE, "w") as f:
        json.dump(expenses, f, indent=2)
