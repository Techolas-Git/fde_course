# FDE Program · course files

Techolas AI Wing × Ztwin · Forward Deployed Engineer (AI Engineering) Program

This repository holds the code, data and starter files for every module. Each module has its own folder, and each folder has a README that says which files go with which unit.

## Get the files

Clone the repository **as your `ai-engineer` folder**, so each module lands where the notes expect it (`~/ai-engineer/F1`, `~/ai-engineer/M4` and so on):

```bash
cd ~
git clone git@github.com:Techolas-Git/fde_course.git ai-engineer
cd ~/ai-engineer/F1
```

Before each new module, get the latest files:

```bash
cd ~/ai-engineer
git pull
```

Do your own work in your own repositories (one per project), not in this one. If you change a file here to try something, `git restore <file>` puts it back before you pull.

## Modules

| Folder | Module | Units |
|---|---|---|
| [`F1/`](F1/) | Programming foundations | F1.01–F1.20 |
| [`F2/`](F2/) | Web, APIs and AI coding | F2.01–F2.15 |
| [`F3/`](F3/) | Data, ML and interview essentials | F3.01–F3.32 |
| [`B1/`](B1/) | Bridge: ML essentials and problem decomposition (working professionals) | B1.01–B1.05 |
| [`M4/`](M4/) | LLM apps, open models and client discovery | M4.01–M4.20 |
| [`M5/`](M5/) | Workflow automation and enterprise integration | M5.01–M5.15 |
| [`M6/`](M6/) | RAG and knowledge systems | M6.01–M6.20 |
| [`M7/`](M7/) | Agents, MCP and voice | M7.01–M7.21 |
| [`M8/`](M8/) | Production AI, infrastructure and security | M8.01–M8.26 |
| [`M9/`](M9/) | Capstone with a partner business | M9.01–M9.15 |
| [`M10/`](M10/) | Job-ready | M10.01–M10.10 |

Your program may not use every module or unit. Your trainer tells you which ones you need.

## Rules

- **No answers here.** Solutions and marking guides are kept by your trainers.
- **No secrets.** Never commit an API key or password. Copy `.env.example` to `.env` (Git ignores `.env`) and put your keys there. Set a spending cap on every key.
- **Course-made data only.** All people, businesses and records in these files are made up for the course.
- **AI coding tools:** not in F1. From F2.04 you may use them, with review, and you record what they did in `AI_USE_LOG.md`.

Questions about the files: ask your trainer.

## Laptop too slow? Use a codespace

The `.devcontainer/` folder sets up a GitHub codespace with the same tools as the laptop setup (Python, Node.js, Docker, PostgreSQL with pgvector). See `.devcontainer/README.md`. Free accounts get about 60 hours a month on the 2-core machine, so use it for the heavy units (M5.12, M6, M8).
