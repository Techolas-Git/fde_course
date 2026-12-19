# F1.07 · Nested data: a list of dictionaries, and a dictionary of lists
# Run: python3 nested_data.py

students = [
    {"name": "Anjali", "marks": 86},
    {"name": "Arjun", "marks": 72},
    {"name": "Fathima", "marks": 94},
]

for s in students:
    print(f"{s['name']}: {s['marks']}")

top = students[0]
for s in students:
    if s["marks"] > top["marks"]:
        top = s
print("Top scorer:", top["name"])

timetable = {
    "Mon": ["Lists", "Tuples"],
    "Tue": ["Dictionaries"],
}
timetable["Tue"].append("Sets")         # change the list inside the dictionary
timetable["Wed"] = ["Files", "CSV"]     # add a new day
print(timetable)
print(timetable["Mon"][1])              # dictionary first, then the list index
