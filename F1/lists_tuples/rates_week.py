# F1.06 build: one week of USD -> INR rates
# Average, highest, lowest, and the days above your limit.
# Run: python3 rates_week.py

days = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")   # never changes: a tuple
rates = [84.12, 84.30, 84.05, 84.47, 84.61, 84.38, 84.22]  # one rate per day: a list
limit = 84.40

average = sum(rates) / len(rates)
highest = max(rates)
lowest = min(rates)

print(f"Average rate: {average:.2f}")
print(f"Highest: {highest} on {days[rates.index(highest)]}")
print(f"Lowest:  {lowest} on {days[rates.index(lowest)]}")

above = []
for i, rate in enumerate(rates):
    if rate > limit:
        above.append(days[i])

print(f"Days above {limit}: {len(above)} {above}")
print("Last 3 days:", rates[-3:])
