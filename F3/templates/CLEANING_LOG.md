# Cleaning log: <dataset name>

Raw file: `data/raw/<file>` (never edited) → clean file: `data/clean/<file>` · Code: `cleaning/<module>.py` · Tests: `tests/`

One row per rule, in the order the code runs them. Every rule needs a **why** (a fact from the data, or the client's answer).

| # | Rule | Why (evidence or client answer) | Rows before | Rows after | Rows changed | Function / test |
|---|---|---|---|---|---|---|
| 1 | | | | | | |

**Checks after cleaning (all must pass):**
- [ ] <e.g. no missing or negative prices>
- [ ] <e.g. every date between 2024-01-01 and today>

**Decisions left open (waiting for the client):**
- <rule we did NOT apply yet, and the question it depends on>
