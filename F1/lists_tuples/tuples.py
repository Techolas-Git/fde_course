# F1.06 · Tuples: a list that cannot change
# Run: python3 tuples.py

kochi = (9.9312, 76.2673)       # (lat, lon): belong together, never change
print(kochi[0], kochi[1])

lat, lon = kochi                # unpacking: one name per item
print(f"Kochi is at {lat}, {lon}")

pair = ("USD", "INR")
print(f"Tracking {pair[0]} to {pair[1]}")

week = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
print(len(week), week.index("Wed"), week[-2:])

# Try this line: Python stops with
# TypeError: 'tuple' object does not support item assignment
# kochi[0] = 10.0
