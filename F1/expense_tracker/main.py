# F1 practice mini-project: expense tracker · main.py (the entry point)
# Fill in each function marked TODO. Run from inside expense_tracker: python3 main.py
import storage


def add_expense(expenses):
    """Ask for date, item, category and amount; append a dictionary; save with storage.save_expenses."""
    # TODO
    pass


def list_expenses(expenses):
    """Print each expense numbered from 1. Print 'No expenses yet.' if the list is empty."""
    # TODO
    pass


def show_totals(expenses):
    """Print the total per category, highest first, then the grand total."""
    # TODO
    pass


def main():
    expenses = storage.load_expenses()
    print(f"Loaded {len(expenses)} expense(s).")
    while True:
        print("\n1) Add expense   2) List expenses   3) Totals by category   4) Quit")
        choice = input("Choose: ").strip()
        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            list_expenses(expenses)
        elif choice == "3":
            show_totals(expenses)
        elif choice == "4":
            print("Bye!")
            break
        else:
            print("Please choose 1 to 4.")


if __name__ == "__main__":
    main()
