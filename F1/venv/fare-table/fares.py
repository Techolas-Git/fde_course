"""fare-table: print Kochi travel fares as a neat table.

Needs one package, tabulate. Set up:
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python3 fares.py
"""
from tabulate import tabulate

FARES = [
    ["Aluva", "Edappally", "Metro", 40],
    ["Edappally", "MG Road", "Metro", 30],
    ["Vyttila", "Kakkanad", "Bus", 20],
    ["High Court", "Fort Kochi", "Water Metro", 40],
]

print(tabulate(FARES, headers=["From", "To", "Mode", "Fare (₹)"], tablefmt="rounded_outline"))
