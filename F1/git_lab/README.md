# F1.13 Git lab: put your expense tracker under Git

Work in the folder that holds your expense tracker (`expense_book.py`, `test_expense_book.py`).

```bash
git init                                  # 1. start a repository here (once)
git status                                # 2. what does Git see?
git add expense_book.py                   # 3. stage one file
git commit -m "Add Expense and ExpenseBook classes"
printf '.venv/\n__pycache__/\n.pytest_cache/\n.env\n' > .gitignore   # 4. keep junk and secrets out
git status                                # .venv/ and __pycache__/ are no longer listed
git add .gitignore test_expense_book.py
git commit -m "Add 6 pytest tests and a .gitignore"
# 5. change some code, then:
git diff                                  # what changed, line by line
git add expense_book.py
git commit -m "Add count() to ExpenseBook"
git restore expense_book.py               # throws away changes you have NOT committed. Careful.
git log --oneline                         # your history
```

**Goal:** at least 4 commits, each a single meaningful step, with a message that says what changed ("Add count() to ExpenseBook", not "update" or "final final").
