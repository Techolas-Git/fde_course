# Currency exchange-rate alert (instructor demo, finished in F1.19)

Every morning at 7, this script fetches the USD→INR rate, saves it to PostgreSQL and sends a
Telegram alert when the rate crosses your limit. Built step by step from F1.01 to F1.19.

## How to run
1. `python3 -m venv .venv && source .venv/bin/activate && pip install -r ../../requirements.txt`
2. `cp ../../.env.example .env` and fill in the database settings, bot token and chat id
3. `psql -f schema.sql` (creates the `rates` table)
4. `python3 alert.py`
5. Tests: `pytest -q`

## Schedule it (cron on your laptop)
Start cron once (WSL: `sudo service cron start`), then `crontab -e` and add one line. It runs whenever the laptop and Ubuntu are on at 07:00; on a real server it runs every day (full paths everywhere, and the venv's own Python):
```
0 7 * * * cd /home/trainer/currency-alert && /home/trainer/currency-alert/.venv/bin/python alert.py >> /home/trainer/currency-alert/alert.log 2>&1
```

## Assumptions
- One rate a day is enough; the ECB publishes reference rates once each working day, so weekend runs repeat Friday's rate.
- "Crossing" means going from at-or-below the limit to above it, so you get one alert, not one every morning.
- The bot only messages chats that pressed **Start** first.

## Limits
- No retry if the API is down at 7 AM: the run logs an error and tries again tomorrow.
- Only one currency pair and one subscriber.

Rates: [Frankfurter](https://frankfurter.dev) (free, no key).
