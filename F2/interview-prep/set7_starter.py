"""Interview Prep Set 7: timed practice (40 minutes, 10 problems, mixed from Sets 1-6).
Write each function, then run:  python3 set7_starter.py   (the checks at the bottom tell you what passes)."""


def reverse_words(sentence: str) -> str:
    """1. 'Kochi is green' -> 'green is Kochi'"""


def is_palindrome(s: str) -> bool:
    """2. Ignore case and spaces: 'Malayalam' -> True"""


def second_largest(nums: list[int]) -> int | None:
    """3. Second largest DISTINCT value, or None. [4, 9, 9, 2] -> 4"""


def char_count(s: str) -> dict[str, int]:
    """4. Count letters (ignore spaces). 'appam' -> {'a': 2, 'p': 2, 'm': 1}"""


def merge_sorted(a: list[int], b: list[int]) -> list[int]:
    """5. Merge two sorted lists without calling sorted()."""


def first_unique(s: str) -> str | None:
    """6. First character that appears once. 'swiss' -> 'w'"""


def two_sum(nums: list[int], target: int) -> tuple[int, int] | None:
    """7. Indexes of two numbers adding to target. [2, 7, 11, 15], 9 -> (0, 1)"""


def rotate(nums: list[int], k: int) -> list[int]:
    """8. Rotate right by k. [1, 2, 3, 4, 5], 2 -> [4, 5, 1, 2, 3]"""


def group_by_city(people: list[dict]) -> dict[str, list[str]]:
    """9. [{'name': 'Anu', 'city': 'Kochi'}, ...] -> {'Kochi': ['Anu', ...], ...}"""


def valid_brackets(s: str) -> bool:
    """10. '([]{})' -> True, '(]' -> False"""


if __name__ == "__main__":
    checks = [
        ("1", lambda: reverse_words("Kochi is green") == "green is Kochi"),
        ("2", lambda: is_palindrome("Malayalam") and not is_palindrome("Kerala")),
        ("3", lambda: second_largest([4, 9, 9, 2]) == 4 and second_largest([5, 5]) is None),
        ("4", lambda: char_count("appam") == {"a": 2, "p": 2, "m": 1}),
        ("5", lambda: merge_sorted([1, 4, 9], [2, 3, 10]) == [1, 2, 3, 4, 9, 10]),
        ("6", lambda: first_unique("swiss") == "w" and first_unique("aabb") is None),
        ("7", lambda: two_sum([2, 7, 11, 15], 9) == (0, 1)),
        ("8", lambda: rotate([1, 2, 3, 4, 5], 2) == [4, 5, 1, 2, 3] and rotate([1, 2], 5) == [2, 1]),
        ("9", lambda: group_by_city([{"name": "Anu", "city": "Kochi"}, {"name": "Rahul", "city": "Thrissur"}, {"name": "Meera", "city": "Kochi"}]) == {"Kochi": ["Anu", "Meera"], "Thrissur": ["Rahul"]}),
        ("10", lambda: valid_brackets("([]{})") and not valid_brackets("(]") and not valid_brackets("((")),
    ]
    passed = 0
    for name, check in checks:
        try:
            ok = bool(check())
        except Exception as e:  # unfinished functions return None and may raise
            ok = False
        passed += ok
        print(f"Problem {name:>2}: {'PASS' if ok else 'not yet'}")
    print(f"{passed}/10 passing")
