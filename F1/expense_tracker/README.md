# Practice mini-project: expense tracker

Practice only, not graded. The graded F1 mini-project (weather lookup tool) comes in F1.19.

## What it must do
A menu that loops until the user quits:

```
1) Add expense   2) List expenses   3) Totals by category   4) Quit
```

1. **Add:** ask for date, item, category and amount. Store the amount as a number.
2. **List:** print every expense, numbered from 1, with the amount lined up.
3. **Totals:** total per category, highest first, and a grand total.
4. Save to `expenses.json` after every add, and load it when the program starts, so nothing is lost when you quit.

## Rules
- Python built-in libraries only (`json`, `pathlib`).
- Two modules, as in F1.08: `storage.py` holds `load_expenses` and `save_expenses` (the only code that touches the file); `main.py` holds `add_expense`, `list_expenses`, `show_totals` and the menu, and imports `storage`.
- `storage.py` must not import `main.py`.
- If the file does not exist yet, start with an empty list.
- Run it from inside this folder: `python3 main.py`

## Stretch goals
- Option 5: show only one category.
- Option 6: the biggest single expense.
- Refuse an amount of 0 or less.
