# Debugging practice (M10.08; freshers' warm-up in M10.07)

Two small course-made repositories, each with ONE planted bug and a complaint from a (made-up) user.

| Repo | What it does | Time |
|---|---|---|
| delivery_slots/ | books courier delivery slots with a capacity | 30 min (freshers' warm-up: 15 min) |
| refund_rules/ | works out cancellation refunds by days before check-in | 30 min |

How to practise (out loud, with a buddy taking notes):
1. Read the complaint. Say what you expect to see.
2. Reproduce: `python3 -m pytest -q` and read the first failure.
3. Find: narrow it down with a print or the debugger. Say each guess before you test it.
4. Fix the smallest thing, run all the tests, add one test for an edge case.
5. Two sentences: what was wrong, how you know it's fixed.

No AI tools in this practice: the exit-loop debugging round doesn't allow them. Answers are with your trainer.
Standard library + pytest only.
