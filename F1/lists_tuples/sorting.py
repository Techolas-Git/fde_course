# F1.06 · sort() changes the list; sorted() gives you a new sorted copy
# Run: python3 sorting.py

marks = [72, 95, 58, 88, 64]

ranked = sorted(marks, reverse=True)   # new list, highest first
print("Original:   ", marks)           # unchanged
print("Sorted copy:", ranked)

marks.sort()                           # sorts the list itself, returns None
print("After sort():", marks)

result = marks.sort()
print("sort() returns:", result)       # a common surprise: None

names = ["Meera", "arjun", "Fathima", "Nithin"]
print(sorted(names))                   # capital letters come before small ones
print(sorted(names, key=str.lower))    # compare as if everything were lowercase
