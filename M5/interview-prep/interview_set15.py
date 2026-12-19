"""Interview Prep Set 15 · A (warm-up) and B (stretch)
Your trainer tells you which half to do (A, B or both). Write each function, then run:
    python3 interview_set15.py
No AI tools. Time yourself: about 10 minutes per A problem, 15 per B problem.
"""

# ---------- Set 15A ----------
# A1. True if two strings use the same letters the same number of times (ignore case and spaces).
def is_anagram(a, b): ...

# A2. Index of the first character that appears only once, or -1.  "kochikozhikode" -> ?
def first_unique(s): ...

# A3. Indices (i, j), i < j, of the two numbers that add to target. Exactly one answer exists. O(n).
def two_sum(nums, target): ...

# A4. True if every bracket ()[]{} is closed in the right order.
def balanced(s): ...

# A5. Move all zeros to the end, keeping the order of the others. Return the new list.
def zeros_last(nums): ...

# A6. Best profit from one buy then one later sell of a share (prices by day). 0 if no profit.
def best_profit(prices): ...

# ---------- Set 15B ----------
# B1. Group words that are anagrams. Return groups sorted: each group sorted, groups by first word.
def group_anagrams(words): ...

# B2. Length of the longest substring with no repeated character.
def longest_unique(s): ...

# B3. Merge overlapping [start, end] shifts (hours). Touching shifts (end == start) merge too.
def merge_shifts(shifts): ...

# B4. The k most common words (lower case), most first; ties alphabetically.
def top_k_words(text, k): ...

# B5. Counsellor call slots [start, end) in minutes: how many counsellors are needed so no two calls overlap for one person?
def counsellors_needed(slots): ...

# B6. Rate limiter: given request times (seconds, sorted) allow at most `limit` in any `window`-second
#     sliding window (t - window < earlier <= t). Return a list of True/False, one per request.
def allowed(times, limit, window): ...


def _tests():
    checks = [
        ("A1", lambda: is_anagram("Listen", "Silent"), True), ("A1 no", lambda: is_anagram("kochi", "kochu"), False),
        ("A2", lambda: first_unique("kochikozhikode"), 2), ("A2 none", lambda: first_unique("aabb"), -1),
        ("A3", lambda: two_sum([45, 60, 95, 30], 90), (1, 3)),
        ("A4", lambda: balanced("{[()()]}"), True), ("A4 no", lambda: balanced("([)]"), False),
        ("A5", lambda: zeros_last([0, 4, 0, 7, 2]), [4, 7, 2, 0, 0]),
        ("A6", lambda: best_profit([310, 295, 330, 301, 342, 290]), 47), ("A6 none", lambda: best_profit([5, 4, 3]), 0),
        ("B1", lambda: group_anagrams(["meat", "team", "kochi", "tame", "chiko"]), [["chiko", "kochi"], ["meat", "tame", "team"]]),
        ("B2", lambda: longest_unique("thiruvananthapuram"), 8), ("B2 empty", lambda: longest_unique(""), 0),
        ("B3", lambda: merge_shifts([[9, 12], [11, 13], [14, 16], [16, 18]]), [[9, 13], [14, 18]]),
        ("B4", lambda: top_k_words("fee fee batch time Batch fee time demo", 2), ["fee", "batch"]),
        ("B5", lambda: counsellors_needed([[540, 570], [550, 600], [560, 580], [600, 630]]), 3),
        ("B6", lambda: allowed([0, 1, 2, 3, 10, 10.5], 3, 5), [True, True, True, False, True, True]),
    ]
    ok = 0
    for name, fn, want in checks:
        try:
            got = fn()
        except Exception as e:
            got = f"error: {e}"
        good = got == want
        ok += good
        print(f"{'PASS' if good else 'FAIL'}  {name}" + ("" if good else f"   got {got!r}, want {want!r}"))
    print(f"\n{ok}/{len(checks)} passed")


if __name__ == "__main__":
    _tests()
