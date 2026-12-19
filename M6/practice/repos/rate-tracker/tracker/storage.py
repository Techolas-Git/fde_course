"""Reading and writing the settings and the rate history (JSON files)."""
import json

CONFIG_FILE = "config.json"


def load_config():
    """Return the settings in config.json as a dictionary."""
    with open(CONFIG_FILE) as f:
        return json.load(f)


def load_history(path):
    """Return the saved history: a list of {"date": ..., "rate": ...} dictionaries."""
    with open(path) as f:
        return json.load(f)


def save_history(path, history):
    """Write the history list back to the file, nicely indented."""
    with open(path, "w") as f:
        json.dump(history, f, indent=2)


def add_rate(history, date, rate):
    """Append a new day to history. Return False if that date is already saved."""
    for row in history:
        if row["date"] == date:
            return False
    history.append({"date": date, "rate": rate})
    return True
