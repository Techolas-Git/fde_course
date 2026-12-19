# F1 practice mini-project: expense tracker · storage.py
# Only reading and writing expenses.json lives here. Fill in both functions.
import json
from pathlib import Path

FILE = Path(__file__).parent / "expenses.json"


def load_expenses():
    """Return the list of expenses saved in FILE, or [] if FILE does not exist."""
    # TODO
    return []


def save_expenses(expenses):
    """Write the list to FILE as JSON (use indent=2)."""
    # TODO
    pass
