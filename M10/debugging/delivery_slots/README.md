# Delivery Slots: booking courier delivery slots (course-made)

Customers pick a 2-hour delivery slot. Each slot has a capacity (how many deliveries the riders can do). A slot is full when its bookings reach the capacity; a full slot must refuse new bookings and suggest the next slot with room.

## The complaint

From the dispatch lead: "The 12 o'clock slot has room for 2 deliveries, but riders got 3 orders for it again today. Customers were promised times we couldn't keep."

## Run it
```
python3 -m pytest -q
```

## Your task (timed: 30 minutes)
Reproduce the problem, find the cause, fix it, make the tests pass, and write two
sentences: what was wrong and how you know it's fixed. Then check with your trainer.
