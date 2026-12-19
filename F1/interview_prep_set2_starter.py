# F1 · Interview Prep Set 2: lists, strings and dictionaries (arrays and hashing)
# Write each function, then run:  python3 interview_prep_set2_starter.py
# Each line printed below should match the "expected" value next to it.
# Use only what you have learned so far. No imports needed.


# 1. Two sum: return the indexes of the two numbers that add up to target.
def two_sum(nums, target):
    pass


# 2. Contains duplicate: True if any value appears twice or more.
def contains_duplicate(nums):
    pass


# 3. Valid anagram: True if the two words use exactly the same letters (ignore case).
def is_anagram(a, b):
    pass


# 4. Missing number: nums holds 0..n with one number missing. Return it.
def missing_number(nums):
    pass


# 5. Move zeros: return a new list with all zeros moved to the end, order kept.
def move_zeros(nums):
    pass


# 6. First unique character: index of the first letter that appears once, or -1.
def first_unique(s):
    pass


# 7. Longest streak of 1s: the most 1s in a row.
def max_ones(nums):
    pass


# 8. Intersection: values in both lists, each once, sorted.
def intersection(a, b):
    pass


# 9. Majority element: the value that appears more than len(nums) // 2 times.
def majority(nums):
    pass


# 10. Best day to buy and sell USD: biggest profit from buying on one day and
#     selling on a LATER day, rounded to 2 decimals. Return 0 if you can never make a profit.
def max_profit(rates):
    pass


print(two_sum([2, 7, 11, 15], 9), "expected [0, 1]")
print(contains_duplicate([1, 2, 3, 1]), "expected True")
print(is_anagram("Listen", "Silent"), "expected True")
print(missing_number([3, 0, 1]), "expected 2")
print(move_zeros([0, 1, 0, 3, 12]), "expected [1, 3, 12, 0, 0]")
print(first_unique("kochikerala"), "expected 1")
print(max_ones([1, 1, 0, 1, 1, 1]), "expected 3")
print(intersection([4, 9, 5], [9, 4, 9, 8, 4]), "expected [4, 9]")
print(majority([2, 2, 1, 1, 1, 2, 2]), "expected 2")
print(max_profit([84.2, 83.9, 84.5, 84.1, 84.8, 84.3]), "expected 0.9")
