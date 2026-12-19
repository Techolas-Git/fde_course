# F1.08 · Walking down a nested JSON response, one step at a time
# Run from inside json_demo: python3 navigate_response.py
import json

with open("data/usd_rates_2026-12-01.json") as f:
    response = json.load(f)

print(list(response.keys()))           # the top level is a dictionary
print(response["base"])                # a string
rates = response["rates"]              # a dictionary inside the dictionary
print(len(rates), "currencies")
print("1 USD =", rates["INR"], "INR")
print("1 USD =", response["rates"]["EUR"], "EUR")   # both steps on one line
print("Amount:", response["amount"], "| Date:", response["date"])

for code, value in rates.items():
    print(f"  {code}: {value}")
