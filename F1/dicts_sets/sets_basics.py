# F1.07 · Sets: unique values, fast "is it in there?" checks
# Run: python3 sets_basics.py
# A set has no order, so we print sorted() copies to get the same output every time.

visits = ["Kochi", "Munnar", "Kochi", "Alleppey", "Munnar", "Kochi"]
unique = set(visits)
print(sorted(unique))
print(len(visits), "visits,", len(unique), "different places")

batch_a = {"Anjali", "Arjun", "Meera"}
batch_b = {"Meera", "Nithin", "Arjun"}

print("In both:", sorted(batch_a & batch_b))      # intersection
print("In either:", sorted(batch_a | batch_b))    # union
print("Only in A:", sorted(batch_a - batch_b))    # difference

batch_a.add("Fathima")
batch_a.add("Anjali")      # already there: nothing changes
print(sorted(batch_a))
print("Nithin" in batch_a)
