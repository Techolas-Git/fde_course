"""F1.12 · Exercise 01 (in class): BankAccount class.

Task: write a class BankAccount with
  - __init__(self, owner, balance=0)
  - deposit(amount): adds money; raise ValueError if amount <= 0
  - withdraw(amount): takes money out; raise ValueError if amount > balance
  - __str__: e.g. "Meera: ₹1500"

Example:
    acc = BankAccount("Meera", 1000)
    acc.deposit(500)
    print(acc)          -> Meera: ₹1500
    acc.withdraw(2000)  -> ValueError: cannot withdraw ₹2000, balance is ₹1500

Hints: use self.balance; `raise ValueError("message")` stops the method.
"""


class BankAccount:
    pass   # TODO


if __name__ == "__main__":
    acc = BankAccount("Meera", 1000)
    acc.deposit(500)
    print(acc)
    try:
        acc.withdraw(2000)
    except ValueError as e:
        print("Refused:", e)
