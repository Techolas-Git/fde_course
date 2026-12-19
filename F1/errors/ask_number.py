# F1.12: keep asking until the input is valid.
# Run: python3 ask_number.py


def ask_amount(prompt):
    while True:
        text = input(prompt)
        try:
            amount = float(text)
        except ValueError:
            print(f"  '{text}' is not a number. Try again.")
            continue
        if amount <= 0:
            print("  The amount must be more than zero.")
            continue
        return amount


if __name__ == "__main__":
    amount = ask_amount("Amount in ₹: ")
    print(f"Saved ₹{amount:.2f}")
