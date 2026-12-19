"""F1.12 · Exercise 06 (homework): keep asking until the input is a valid whole number.

Task: ask_int(prompt, low, high) keeps asking until the user types a whole number
between low and high (inclusive), then returns it as an int.

Example run:
    How many people (1-10)? five
      'five' is not a whole number.
    How many people (1-10)? 25
      Please enter a number from 1 to 10.
    How many people (1-10)? 4
    Splitting between 4 people.

Hints: while True, try int(text), except ValueError, continue.
Test without typing: printf 'five\\n25\\n4\\n' | python3 ex06_ask_number.py
"""


def ask_int(prompt, low, high):
    pass   # TODO


if __name__ == "__main__":
    n = ask_int("How many people (1-10)? ", 1, 10)
    print(f"Splitting between {n} people.")
