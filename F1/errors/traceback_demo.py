# F1.12: read a traceback from the BOTTOM up.
# Run: python3 traceback_demo.py   (it crashes on purpose)


def parse_amount(text):
    return float(text)                # 3. the error happens here


def add_expense(book, item, amount_text):
    amount = parse_amount(amount_text)    # 2. called from here
    book.append({"item": item, "amount": amount})


book = []
add_expense(book, "Chai", "15")
add_expense(book, "Auto", "eighty")   # 1. the bad value starts here
print(book)
