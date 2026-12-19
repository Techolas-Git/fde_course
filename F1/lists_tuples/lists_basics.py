# F1.06 · Lists: make one, read from it, change it
# Run: python3 lists_basics.py

cities = ["Kochi", "Thrissur", "Kozhikode", "Kannur", "Kollam"]

print(cities)                  # the whole list
print(len(cities))             # how many items: 5
print(cities[0])               # the first item is at index 0
print(cities[-1])              # -1 is the last item
print(cities[1:3])             # index 1 and 2 (the stop, 3, is NOT included)
print(cities[:2])              # the first two
print(cities[-2:])             # the last two

cities.append("Alappuzha")     # add to the end
cities.insert(1, "Ernakulam")  # add at index 1, everything after moves right
cities.remove("Kannur")        # remove the first item equal to "Kannur"
last = cities.pop()            # remove the last item and give it back
print("Popped:", last)
print(cities)

print("Kollam" in cities)      # True
print("Munnar" in cities)      # False

for i, city in enumerate(cities):
    print(i, city)
