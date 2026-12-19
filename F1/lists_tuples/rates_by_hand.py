# F1.06 · The same highest/lowest, without max() and min()
# Interviewers often ask you to do this with a loop.
# Run: python3 rates_by_hand.py

rates = [84.12, 84.30, 84.05, 84.47, 84.61, 84.38, 84.22]

highest = rates[0]
lowest = rates[0]
total = 0
for rate in rates:
    if rate > highest:
        highest = rate
    if rate < lowest:
        lowest = rate
    total = total + rate

print("Highest:", highest)
print("Lowest:", lowest)
print("Average:", round(total / len(rates), 2))
