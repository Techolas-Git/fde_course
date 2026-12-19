"""Interview Prep Set 3: sorting and searching (10 easy problems, about 45 min).

Fill in each function. Run this file: every check prints OK or shows what went wrong.
Rules: don't use list.index() or `in` for problems 1, 2 and 5 (write the loop yourself).
"""


# 1. Linear search: index of target in items, or -1.
def linear_search(items, target):
    pass


# 2. Binary search: items is sorted. Index of target, or -1. Halve the range each step.
def binary_search(items, target):
    pass


# 3. Sort students by marks, highest first. students = [("Anjali", 88), ...]
def rank_students(students):
    pass


# 4. The k-th smallest number (k=1 is the smallest). Don't change the original list.
def kth_smallest(numbers, k):
    pass


# 5. First and last index of target in a sorted list, as a tuple. (-1, -1) if missing.
def first_and_last(items, target):
    pass


# 6. Is the list sorted from smallest to largest? True/False.
def is_sorted(items):
    pass


# 7. Merge two sorted lists into one sorted list without calling sort()/sorted().
def merge_sorted(a, b):
    pass


# 8. Where would target go in a sorted list to keep it sorted? (index)
def insert_position(items, target):
    pass


# 9. The numbers 1..n with one missing (any order). Return the missing one.
def missing_number(numbers, n):
    pass


# 10. Sort words by length, shortest first; words of the same length keep their order.
def sort_by_length(words):
    pass


def check(name, got, expected):
    print(("OK   " if got == expected else "FAIL ") + f"{name}: got {got!r}, expected {expected!r}")


if __name__ == "__main__":
    check("1", linear_search([7, 3, 9, 3], 9), 2)
    check("1b", linear_search([7, 3, 9], 5), -1)
    check("2", binary_search([2, 5, 8, 12, 16, 23, 38], 23), 5)
    check("2b", binary_search([2, 5, 8, 12], 7), -1)
    check("3", rank_students([("Anjali", 88), ("Rahul", 92), ("Diya", 75)]),
          [("Rahul", 92), ("Anjali", 88), ("Diya", 75)])
    check("4", kth_smallest([40, 10, 30, 20], 2), 20)
    check("5", first_and_last([1, 2, 2, 2, 5], 2), (1, 3))
    check("5b", first_and_last([1, 3], 2), (-1, -1))
    check("6", is_sorted([1, 2, 2, 9]), True)
    check("6b", is_sorted([3, 1]), False)
    check("7", merge_sorted([1, 4, 9], [2, 3, 10]), [1, 2, 3, 4, 9, 10])
    check("8", insert_position([10, 20, 30], 25), 2)
    check("9", missing_number([3, 1, 5, 2], 5), 4)
    check("10", sort_by_length(["chai", "dosa", "idli", "appam", "puttu", "vada"]),
          ["chai", "dosa", "idli", "vada", "appam", "puttu"])
