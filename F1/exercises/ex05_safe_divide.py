"""F1.12 · Exercise 05 (in class): safe division.

Task: safe_divide(a, b) returns a / b, but returns None and prints a friendly
message when b is 0. Catch ZeroDivisionError; don't check with `if b == 0`.

Example:
    safe_divide(900, 3)  -> 300.0
    safe_divide(900, 0)  -> prints "Can't divide by zero." and returns None
"""


def safe_divide(a, b):
    pass   # TODO


if __name__ == "__main__":
    print(safe_divide(900, 3))
    print(safe_divide(900, 0))
