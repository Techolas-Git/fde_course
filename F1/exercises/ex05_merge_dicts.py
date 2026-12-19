# F1.06 · Exercise 05: Merge two stock lists  (In class)
#
# Task: A shop in Kochi has two deliveries. Merge them into one dictionary.
#   If an item is in both, ADD the quantities. Print the merged dictionary.
#
# Example
#   Input (already in the code below):
#     first  = {"rice": 10, "sugar": 5, "tea": 2}
#     second = {"sugar": 3, "tea": 4, "coconut oil": 6}
#   Output:
#     {'rice': 10, 'sugar': 8, 'tea': 6, 'coconut oil': 6}
#
# Hints:
#   - Start with a copy: merged = dict(first)
#   - Loop over second.items() and use .get(item, 0).
#
# Run it:  python3 ex05_merge_dicts.py

first = {"rice": 10, "sugar": 5, "tea": 2}
second = {"sugar": 3, "tea": 4, "coconut oil": 6}

# Write your code below this line
