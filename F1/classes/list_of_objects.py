# F1.11: many objects in one list.
# Run: python3 list_of_objects.py
from class_basics import MetroCard   # reuse the class from Part 1

cards = [MetroCard("Meera", 150), MetroCard("Rahul", 40), MetroCard("Fathima", 320)]

for card in cards:
    card.pay(50)

for card in cards:
    print(card)

total = 0
for card in cards:
    total += card.balance
print(f"Money left on all cards: ₹{total}")
