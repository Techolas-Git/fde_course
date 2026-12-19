"""The alert rule: is a rate above the limit?"""


def check(rate, limit):
    """Return a one-line message about rate compared with limit."""
    if rate > limit:
        return f"ALERT: {rate} is above your limit of {limit}"
    return f"OK: {rate} is at or below your limit of {limit}"
