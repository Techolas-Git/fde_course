# F1.09 lab: reading rate-tracker

Clone it, `cd rate-tracker`, then answer each question in one or two lines. Use the 5-step method: README → entry point → imports → trace one feature → search.

1. In one sentence, what does this project do? Where did you find out?
2. Which file is the entry point? Give two clues that told you.
3. List the modules `main.py` imports. Which one comes with Python and which ones live in this repo?
4. Where is the alert limit set, and what is its value?
5. Trace `python3 main.py summary`. Write the functions that run, in order.
6. What does `stats.change()` return for the sample data? Is the rate going up or down?
7. You want the alert to also say by how much the rate is above the limit. Which function would you change?
8. Use `grep -rn "history_file" .` In which files does `history_file` appear?
9. Go up one folder (`cd ..`) and run `python3 rate-tracker/main.py summary`. What happens, and why?
10. Run `python3 main.py add 2026-12-07 84.90`. What does it print, and which line of code decides that?

**Small change (do it locally, don't commit):** make `summary` also print `Days in history: 14`, using the real count. Run it to check. Then undo your change with `git checkout -- .` and run `git status` to see a clean repo.
