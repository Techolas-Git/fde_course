# Instructor demo: the currency exchange-rate alert, F1.11–F1.14

The rate history from F1.08 grows up, one step per unit. Each step folder is complete on its own.

| Folder | Unit | What changes |
|---|---|---|
| `step1_class/` | F1.11 | `RateHistory` class: `load`, `save`, `add`, `latest`, `above` |
| `step2_errors/` | F1.12 | Missing or broken JSON no longer crashes; negative rates raise `ValueError` |
| `step3_tests/` | F1.13 | 7 pytest tests (`cd step3_tests && pytest -v`) |
| `step4_feature/` | F1.14 | `average_last(days)` + 3 more tests. The trainer builds this on a branch and opens a PR |

Run steps 1–2 from this `rate_history_demo/` folder, e.g. `python3 step1_class/rate_history.py`.
Reset the history after a run: `cp data/rate_history_backup.json data/rate_history.json`

F1.17 calls the live exchange-rate API and F1.16 moves the history into PostgreSQL.
