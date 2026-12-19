# F1.11: your first class. A Kochi Metro card.
# Run: python3 class_basics.py


class MetroCard:
    """A blueprint for metro cards. Each card is an object."""

    def __init__(self, owner, balance=0):
        self.owner = owner          # attribute: data the object keeps
        self.balance = balance

    def top_up(self, amount):       # method: something the object can do
        self.balance += amount

    def pay(self, fare):
        if fare > self.balance:
            print(f"{self.owner}: not enough balance for ₹{fare}")
            return False
        self.balance -= fare
        return True

    def __str__(self):              # what print() shows
        return f"{self.owner}'s card: ₹{self.balance}"


if __name__ == "__main__":     # demo lines run only when you run this file
    anjali = MetroCard("Anjali", 100)    # object 1
    arjun = MetroCard("Arjun")           # object 2, balance uses the default 0

    anjali.pay(40)
    arjun.top_up(200)
    arjun.pay(60)
    arjun.pay(500)

    print(anjali)
    print(arjun)
    print(type(anjali))
