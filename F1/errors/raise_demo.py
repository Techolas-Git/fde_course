# F1.12: raise your own error when a value makes no sense.
# Run: python3 raise_demo.py


def withdraw(balance, amount):
    if amount <= 0:
        raise ValueError("amount must be more than zero")
    if amount > balance:
        raise ValueError(f"cannot withdraw ₹{amount}, balance is ₹{balance}")
    return balance - amount


print(withdraw(1000, 300))
for bad in [-50, 5000]:
    try:
        withdraw(1000, bad)
    except ValueError as e:
        print("Refused:", e)
