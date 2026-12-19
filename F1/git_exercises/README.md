# Git and GitHub exercises (F1.13–F1.15)

| # | Exercise | When |
|---|---|---|
| 1 | `git init` a folder and make 3 commits with good messages | F1.13, in class |
| 2 | Add a `.gitignore` that keeps `.venv/` out, and prove it with `git status` | F1.13, in class |
| 3 | Make a branch, commit on it, and merge it back | F1.14, in class |
| 4 | Resolve the planned merge conflict in `expense-buddy-class` | F1.14, in class |
| 5 | Open a PR with a description (what, why, how to test) | F1.15, in class |
| 6 | Review a classmate's PR using the checklist (assessed) | F1.15, in class |

Full instructions, examples and hints are in the **F1.13 Exercises** doc in Drive.

## Exercise 4 in short (planned merge conflict)
```bash
git clone git@github.com:Techolas-Git/expense-buddy-class.git   # offline: git clone ~/ai-engineer/F1/practice-repos/expense-buddy-v3.git expense-buddy-class
cd expense-buddy-class
git switch -c conflict-<yourname> origin/practice/add-health-category
git merge main                        # CONFLICT in expenses.py
# open expenses.py, keep BOTH new categories, delete the <<<<<<< ======= >>>>>>> lines
git add expenses.py
git commit -m "Merge main: keep both health and shopping"
pytest                                 # still green?
```
