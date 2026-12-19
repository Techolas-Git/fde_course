# A3 · Write a Pydantic model Student that REJECTS bad data:
#   name: 2–50 characters · age: 16–60 · email: must contain "@" · batch: one of "weekday", "weekend"
# Then run the 4 test inputs below and print which pass and why the others fail.
from pydantic import BaseModel, Field, ValidationError

# your model here

TESTS = [
    {"name": "Anjali Nair", "age": 21, "email": "anjali@example.com", "batch": "weekday"},
    {"name": "A", "age": 21, "email": "a@example.com", "batch": "weekday"},
    {"name": "Rahul K", "age": 12, "email": "rahul.example.com", "batch": "weekday"},
    {"name": "Fathima", "age": 24, "email": "f@example.com", "batch": "sunday"},
]
