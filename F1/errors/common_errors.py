# F1.12: the five errors you will meet most. Each one is caught so the file keeps going.
# Run: python3 common_errors.py
import json

print("1. ValueError: right type, wrong value")
try:
    int("25 rupees")
except ValueError as e:
    print("   ", e)

print("2. KeyError: that key is not in the dictionary")
try:
    prices = {"chai": 15, "puffs": 20}
    prices["samosa"]
except KeyError as e:
    print("    missing key:", e)

print("3. FileNotFoundError: no file at that path")
try:
    open("data/no_such_file.json")
except FileNotFoundError as e:
    print("   ", e)

print("4. TypeError: wrong type for the operation")
try:
    "Total: " + 250
except TypeError as e:
    print("   ", e)

print("5. json.JSONDecodeError: the file is not valid JSON")
try:
    with open("data/broken.json") as f:
        json.load(f)
except json.JSONDecodeError as e:
    print("   ", e)
