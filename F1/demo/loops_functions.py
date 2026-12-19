# Demo (F1.05): loops and functions

# for loop with range
for n in range(1, 6):
    print(f"5 x {n} = {5 * n}")

# accumulator pattern: add up 1 to 100
total = 0
for n in range(1, 101):
    total = total + n
print("Sum of 1 to 100 is", total)

# while loop: keep asking until the answer is right
secret = 7
guess = 0
while guess != secret:
    guess = int(input("Guess a number from 1 to 10: "))
print("You got it!")

# break and continue
for n in range(1, 11):
    if n == 3:
        continue        # skip 3
    if n == 8:
        break           # stop the loop at 8
    print(n, end=" ")
print()


# functions
def convert(amount, rate):
    """Convert an amount using a rate and return the result."""
    return amount * rate


def greet(name, greeting="Hello"):
    print(f"{greeting}, {name}!")


print(convert(100, 84.25))
greet("Asha")
greet("Rahul", "Welcome")
