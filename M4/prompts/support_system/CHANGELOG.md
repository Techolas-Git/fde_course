# support_system: changelog

Newest first. Every change gets a line here AND a new version file, and the eval set is run before the change is merged.
Eval scores are from `python3 evals/run_prompt_eval.py` (20-question support eval set from M4.03).

| Version | Date | What changed | Why | Eval (20 Qs) |
|---|---|---|---|---|
| v3 | 2026-12-14 | "Not in the facts → say so" rule; conditions must be stated; 3 examples (order question, Malayalam, off-topic) | v2 still invented an order status, answered Malayalam in English, and dropped "unopened" | 19/20 (sample run) |
| v2 | 2026-12-14 | Rebuilt with the 6 parts and XML-style tags; full facts in `<facts>`; rules say what to do | v1 missed facts (India only, UPI, unopened) and had no language or order rules | 17/20 (sample run) |
| v1 | 2026-12-14 | Moved out of the Python code into this file, unchanged | Prompts belong in files under Git, not in strings | 12/20 (sample run) |

"Sample run" = the recorded course replies in `recordings/`. Re-run with your key and write your real score here.
