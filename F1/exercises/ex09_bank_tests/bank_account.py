"""Given code for exercise 9 (a working BankAccount). Write the tests in test_bank_account.py."""


class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("deposit must be more than zero")
        self.balance += amount

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError(f"cannot withdraw ₹{amount}, balance is ₹{self.balance}")
        self.balance -= amount

    def __str__(self):
        return f"{self.owner}: ₹{self.balance}"
