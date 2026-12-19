# Change log: `<project>` launch (M8.19 → M8.20)

Every change after launch, however small, gets a line BEFORE it ships. The adoption report's "what changed because of
users" comes from here. Worked example: data/launch/change_log.jsonl (course-made launch week).

| ID | When (IST) | What changed | Why (which user report or trace) | Kind | By | How it was checked | How to undo it |
|---|---|---|---|---|---|---|---|
| C1 | `<date time>` | `<one line>` | `<issue id / trace id>` | data · code · prompt · flag · config | `<name>` | `<evals, smoke test, false_blocks>` | `<the rollback>` |

Rules
- Through the release path you practised: eval gate, smoke test, a way back (M8.17). No hot edits in production.
- One change at a time when you can: otherwise you can't tell which one helped (launch/usage_report.py compares
  before and after each change).
- A change you decided NOT to make goes in too, with the reason ("Malayalam answers: not this week; model quality
  unchecked").
