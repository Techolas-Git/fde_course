# rate-tracker

Keeps a daily history of one exchange rate (USD → INR by default) and tells you when the latest rate crosses your limit.

Python 3.10 or newer. Uses only Python's built-in libraries, so there is nothing to install.

## Run it

Always run the commands from **inside** the `rate-tracker` folder:

```
cd rate-tracker
python3 main.py summary                 # average, highest, lowest, change
python3 main.py history                 # every saved day, with a small bar chart
python3 main.py alert                   # is the latest rate above the limit?
python3 main.py add 2026-12-08 84.55    # save a new day's rate
```

## Settings

`config.json` holds the currency pair, the alert limit and where the history file is:

```json
{"base": "USD", "target": "INR", "limit": 84.4, "history_file": "data/rate_history.json"}
```

## Project layout

```
rate-tracker/
├── main.py              entry point: reads the command and calls the right function
├── config.json          settings
├── data/
│   └── rate_history.json    one {"date", "rate"} entry per day
└── tracker/
    ├── __init__.py      marks tracker/ as a package
    ├── storage.py       reading and writing config.json and the history file
    ├── stats.py         average, highest, lowest, change
    ├── alerts.py        the alert rule
    └── report.py        turns numbers into the text you see
```

## How it works

`main.py` loads the settings and the history, looks at the command you typed (`sys.argv[1]`) and calls one function from the `tracker` package. Nothing talks to the internet yet: you add rates by hand with `add`.
