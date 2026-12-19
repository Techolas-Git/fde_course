# F1.06 · Dictionaries: look things up by a key
# Run: python3 dicts_basics.py

student = {"name": "Anjali", "city": "Kochi", "marks": 86}

print(student["name"])                      # Anjali
print(student.get("phone"))                 # None: no crash for a missing key
print(student.get("phone", "not given"))    # your own default

student["phone"] = "98470 12345"            # add a new key
student["marks"] = 91                       # update an existing key
del student["city"]                         # delete a key
print(student)

for key, value in student.items():
    print(key, "->", value)

print(list(student.keys()))
print("marks" in student)                   # checks the keys, not the values

# Try this line: Python stops with KeyError: 'phone_2'
# print(student["phone_2"])
