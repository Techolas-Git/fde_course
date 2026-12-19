"""Given code for exercise 8. Do not change it: write tests for it."""


def is_palindrome(text):
    """True if text reads the same backwards, ignoring spaces and upper/lower case."""
    cleaned = text.replace(" ", "").lower()
    return cleaned == cleaned[::-1]
