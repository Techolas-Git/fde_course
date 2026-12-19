# SPEC · Data analyst agent (graded mini-project, M4) · due M4.15

Give this file to Antigravity or Gemini Code Assist one section at a time. Review every diff before you accept it.

## The client
Kayal Mart's owner runs 6 shops in Kerala. She wants to ask business questions in plain English
or simple Manglish ("Kakkanad branch-il November-il ethra sale aayi?") and get an answer in words,
with the SQL shown so her accountant can check it.

## Must have (marking: 20 points)
1. **At least 3 tools**, one job each: `list_tables`, `describe_table`, `run_sql` (you may add more).
2. **SQL safety, 4 layers** (tested):
   - Layer 1: connect as the read-only user `analyst_ro` (readonly_user.sql). Never the owner.
   - Layer 2: `check_sql()` lets through ONE `SELECT`/`WITH` only, on the 3 allowed tables.
   - Layer 3: row limit (50) and a 3-second timeout on every query.
   - Layer 4: every query is logged and shown with the answer.
3. **Loop safety:** step limit (6), tool errors returned to the model, retries with backoff on the model call.
4. **Evals:** `python3 data_agent/run_eval.py` scores at least **8 of the 10** questions. Put the results table in the README.
5. **At least 4 tests** of your own (the starter tests count once they pass; add at least 2 more).
6. **AI use log** (AI_USE_LOG.md) and a README from README_TEMPLATE.md.
7. Submit as a **pull request** to the course repo (fallback until the repo exists: zip + screen recording).

## Build order (small steps)
1. Run setup_kayal.sql and readonly_user.sql. Prove Layer 1: `DELETE` as analyst_ro fails (Exercise D1).
2. `check_sql()`: make the starter guard tests pass one at a time (Exercise D2).
3. `run_sql()`: wrap with the row limit, timeout and audit log (Exercise D3).
4. `agent.py`: the system prompt + `run_tool_loop` with your 3 tools. Try 3 questions by hand.
5. `run_eval.py`: run all 10. Read every FAIL and its SQL. Fix the prompt or the tools, not the eval.
6. README with the eval table, safety layers, assumptions and known limits. Open the PR.

## Out of scope
Charts, a web UI, writing to the database, other tables.
