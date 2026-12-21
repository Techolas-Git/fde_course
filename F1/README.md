# F1 · Programming Foundations: course files

Put this folder at `~/ai-engineer/F1` (Ubuntu/WSL2 or Mac). F1.01–F1.10 use Python's built-in libraries only. From F1.12 you install packages inside a virtual environment (below).

| Folder | What's inside | Units |
|---|---|---|
| `shell/` | Linux shell practice files | F1.02–F1.03 |
| `demo/` | Code the trainer runs live: `hello.py`, `variables.py`, `currency_converter.py`, `loops_functions.py` | F1.03–F1.05 |
| `quiz-game/` | Practice mini-project starter (quiz game) | F1.05 |
| `lists_tuples/` | Lists, sorting, tuples, and the rates build (`rates_week.py`) | F1.06 |
| `dicts_sets/` | Dictionaries and the contact book build (`contact_book.py`); nested data and sets | F1.06–F1.07 |
| `files_csv/` | Paths, text files, CSV, and expense tracker v1 | F1.07 |
| `json_demo/` | JSON basics, the instructor demo step (`demo_rates.py`) and expense tracker v2 | F1.08 |
| `modules/` | A tiny module and a script that imports it, and the expense tracker split into `storage.py` + `main.py` | F1.08 |
| `repo-lab/` | Lab sheets: code-reading questions, call-flow template, bug-hunt notes template | F1.09–F1.10 |
| `practice-repos/` | Offline copies of `rate-tracker` and `expense-buddy`, for when GitHub is not reachable | F1.09–F1.10 |
| `classes/` | `MetroCard` class, a list of objects, inheritance, and the expense tracker as `Expense` + `ExpenseBook` | F1.11 |
| `errors/` | Reading a traceback, the 5 common errors, try/except/else/finally, `raise`, input validation, the safe `ExpenseBook` | F1.12 |
| `venv/fare-table/` | A tiny repo that needs one package (`tabulate`). Practise `venv` + `pip` on it | F1.12 |
| `testing/` | `assert`, `expense_book.py` + 6 pytest tests, and `failing_demo/` (read a failing test; run it from inside its folder) | F1.13 |
| `git_lab/` | The Git lab steps: put your expense tracker under Git | F1.13 |
| `rate_history_demo/` | Instructor demo: `RateHistory`, one step per unit (`step1_class/` … `step4_feature/`) | F1.11–F1.14 |
| `git_exercises/` | The 6 Git/GitHub exercises | F1.13–F1.15 |
| `templates/` | `PULL_REQUEST_TEMPLATE.md` and `CODE_REVIEW_CHECKLIST.md` | F1.14–F1.15 |
| `practice-repos/expense-buddy-v3.git` | Offline copy of the class practice repo for pull requests, github.com/Techolas-Git/expense-buddy-class (bugs fixed, tests, PR template, a branch with a planned merge conflict) | F1.14–F1.15 |
| `sql/` | First tables and queries, Python + PostgreSQL (`psycopg`), the SQL-injection demo, forgetting `commit()` | F1.16 |
| `sample-data/` | `school.sql` (students, courses, enrolments) for the SQL exercises, and `bookshop.sql` | F1.16 |
| `apis/` | First API call, the Kochi weather lab, a careful call (timeout, status codes, one retry), Telegram chat id and send | F1.17 |
| `async/` | Async basics (no internet needed) and 10 cities one by one vs all at once | F1.18 (optional) |
| `cron/` | `crontab.txt`: the daily line and a 2-minute test line, with full paths and a log | F1.19 |
| `demo/currency-alert/` | The finished instructor demo: live rate → PostgreSQL → Telegram, run every morning by cron | F1.16–F1.19 |
| `mini-project/weather-lookup/` | Starter for the **graded** weather lookup tool (PR due at the end of F1.19) | F1.19 |
| `project/weather-alert-bot/` | Starter for the weather alert bot (optional, reviewed with feedback, shown at demo day) | F1.20 |
| `tools/mock_api.py` | Offline copy of the weather, exchange-rate and Telegram APIs. Run it and point the `*_URL` lines in `.env` at `http://localhost:8000` | F1.17–F1.20 |
| `requirements.txt`, `.env.example`, `.gitignore` | Packages for F1.16–F1.20; copy `.env.example` to `.env` and put your own values in it (never commit `.env`) | F1.16 |
| `expense_tracker/` | Practice mini-project: brief and two starter files (`storage.py`, `main.py`) | F1.07–F1.10 |
| `exercises/` | Starter files. Read the task at the top, write your code below it. The header line of each file names its unit (for example `F1.06 · Exercise 01`). `exercises/README.md` lists the F1.11–F1.13 problems; 8–10 are folders with pytest tests. `exercises/sql/`, `exercises/api/` and `exercises/async/` hold the F1.16–F1.18 starters | F1.04–F1.18 |
| `exercises/data/` | Sample files some exercises read (`notes.txt`, `marks.csv`, `weather_kochi.json`, `settings*.json`) | F1.07–F1.12 |
| `interview_prep_set1_starter.py`, `interview_prep_set2_starter.py`, `interview_prep_set3_starter.py` | Interview-style coding problems (set 3: sorting and searching, with self-checks) | homework |

## Set up the virtual environment once (from F1.12)

```
cd ~/ai-engineer/F1
python3 -m venv .venv
source .venv/bin/activate
pip install pytest tabulate
```

From F1.16, also install the packages for the database and API units:

```
pip install -r requirements.txt
cp .env.example .env      # then put your own values in .env
```

On Ubuntu/WSL, if `python3 -m venv` says *ensurepip is not available*, run `sudo apt install python3-venv` first. Run the tests in any folder with `pytest -v` from inside that folder.

## How to run the code

Go **into** the file's folder, then run it:

```
cd ~/ai-engineer/F1/lists_tuples
python3 rates_week.py
```

Some scripts read or write files next to them (`expenses.csv`, `notes.txt`). Run them from inside their own folder, or Python will not find those files. F1.07 explains why.

## Data and credits
The weather labs, the weather lookup tool and the alert bot use the free [Open-Meteo](https://open-meteo.com) API: no key, free for non-commercial and learning use (up to 10,000 calls a day). Its data is CC BY 4.0, so every README and demo that shows the weather keeps this line: *Weather data by Open-Meteo.com (CC BY 4.0).* `tools/mock_api.py` gives the same answers offline. All other F1 data is course-made.

Solutions live with the trainers.
