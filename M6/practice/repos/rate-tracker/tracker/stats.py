"""Simple statistics on the rate history."""


def rates_only(history):
    """Return just the rates, in date order."""
    rates = []
    for row in history:
        rates.append(row["rate"])
    return rates


def average(history):
    rates = rates_only(history)
    return sum(rates) / len(rates)


def highest(history):
    """Return the whole row (date and rate) with the highest rate."""
    best = history[0]
    for row in history:
        if row["rate"] > best["rate"]:
            best = row
    return best


def lowest(history):
    """Return the whole row (date and rate) with the lowest rate."""
    worst = history[0]
    for row in history:
        if row["rate"] < worst["rate"]:
            worst = row
    return worst


def change(history):
    """Latest rate minus the first rate. Positive means the rate went up."""
    return history[-1]["rate"] - history[0]["rate"]
