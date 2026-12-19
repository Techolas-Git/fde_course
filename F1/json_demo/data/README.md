# Saved API responses

`usd_rates_2026-12-01.json` and `usd_rates_2026-12-02.json` are **sample** responses in the same shape as the
Frankfurter exchange-rate API that the instructor demo uses (`https://api.frankfurter.app/latest?from=USD`).
The numbers are realistic but not real rates. In F1.17 the demo calls the live API instead of reading these files.

`rate_history.json` is the history the demo adds to. `rate_history_backup.json` is a clean copy:

    cp data/rate_history_backup.json data/rate_history.json
