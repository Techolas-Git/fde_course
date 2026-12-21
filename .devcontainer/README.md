# Codespaces setup

This folder makes a GitHub codespace open with the same tools as the laptop setup (F1.02):
Ubuntu 24.04, Python 3 with venv, Node.js (for `npx n8n`), Docker, PostgreSQL with pgvector,
SQLite and Tesseract (with Malayalam). The course code is linked as `~/ai-engineer`.

Use it when your laptop can't keep up (see *If your laptop can't keep up – free alternatives*
in the F1.02 folder), mainly for the heavy units: M5.12 (Docker), M6 (pgvector) and M8.

## How to use

1. On GitHub, open the repository, then **Code › Codespaces › Create codespace on main**.
   Pick the 2-core machine.
2. Wait for the setup to finish (a few minutes the first time). The terminal prints "Ready".
3. Work as the notes say, from `~/ai-engineer/<module>`.
4. **Stop the codespace when you finish** (it also stops itself after 30 minutes idle),
   and delete codespaces you no longer need.

Free personal accounts get 120 core-hours and 15 GB of storage a month: about 60 hours on a
2-core machine. That is not enough for every class, so use it for the heavy units.

## Your own repositories

To get the same setup in one of your own project repos, copy this `.devcontainer` folder into it.
Put API keys in **Codespaces secrets** (GitHub › Settings › Codespaces), never in code.
