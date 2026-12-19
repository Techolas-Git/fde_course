# F1.11: inheritance in one short example. A StudentCard IS a MetroCard,
# with one change: fares cost 20% less.
# Run: python3 inheritance_demo.py


class MetroCard:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self.balance = balance

    def pay(self, fare):
        if fare > self.balance:
            return False
        self.balance -= fare
        return True

    def __str__(self):
        return f"{self.owner}'s card: ₹{self.balance}"


class StudentCard(MetroCard):          # (MetroCard) = "inherits from"
    def pay(self, fare):
        discounted = fare * 0.8
        return super().pay(discounted)  # reuse the parent's pay()


normal = MetroCard("Ravi", 100)
student = StudentCard("Sneha", 100)
normal.pay(50)
student.pay(50)
print(normal)
print(student)
print(isinstance(student, MetroCard))
