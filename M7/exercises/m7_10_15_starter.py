"""Exercises E12–E17 for M7.10–M7.15 (the code parts). Written parts are in the Exercises docs.
The M7.21 code task is practice/voice_bot (python3 practice/voice_bot/my_voice_bot.py --check);
the M7.15 code task comes in the change pack your trainer hands out in class.

    python3 exercises/m7_10_15_starter.py          # runs the checks: each says PASS or TODO

E12 (M7.10)  shorten_first: make the first sentence short so the caller hears something within the budget
E13 (M7.10)  my_wer: word error rate, written yourself
E14 (M7.21)  confirm_line: read the booking back in one short sentence and ask for a yes
E15 (M7.11)  Breaker: closed -> open after 3 failures -> half-open after `reset_after` -> closed on success
E16 (M7.11)  run_with_budget: stop BEFORE the next step would pass the rupee budget
E17 (M7.11)  path_check: check an agent's trace, not just its answer
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from voice.pipeline import run_turn, check_budget, REPLY       # noqa: E402,F401
from voice.wer import wer                                       # noqa: E402,F401  (to compare with yours)
from reliability.clock import FakeClock                         # noqa: E402,F401


# ---------- E12 (M7.10) a short first sentence ----------
def shorten_first(reply):
    """TODO: return the same reply, but with a first sentence of at most 6 words, so streaming TTS starts sooner.
    E.g. split 'Sure, a table for four on Saturday at 8 pm.' at the first comma: 'Sure. A table for four ...'
    Keep every word of the reply (only punctuation and capitals may change)."""
    raise NotImplementedError


# ---------- E13 (M7.10) word error rate ----------
def my_wer(reference, heard):
    """TODO: (substitutions + deletions + insertions) / number of reference words. Lower-case; split on spaces.
    Use the edit-distance table (dynamic programming), word by word."""
    raise NotImplementedError


# ---------- E14 (M7.21) read the booking back ----------
def confirm_line(slots):
    """TODO: {'day': 'saturday', 'time': '8 pm', 'people': 4} -> 'Saturday, 8 pm, 4 people. Shall I book it?'
    At most 2 sentences, each under 15 words; every detail in it; ends with a question."""
    raise NotImplementedError


# ---------- E15 (M7.11) a circuit breaker ----------
class Breaker:
    """TODO: call(fn) runs fn. After `fail_max` failures in a row: state 'open' and call() raises RuntimeError at once
    WITHOUT calling fn. After `reset_after` seconds (clock.now()): 'half-open', one trial call; success -> 'closed',
    failure -> 'open' again."""

    def __init__(self, fail_max=3, reset_after=30, clock=None):
        self.state = "closed"
        raise NotImplementedError

    def call(self, fn):
        raise NotImplementedError


# ---------- E16 (M7.11) a rupee budget that stops cleanly ----------
def run_with_budget(step_costs, max_rs):
    """TODO: 'run' steps whose costs (Rs) are in step_costs, in order. Before each step, estimate its cost as the LAST
    step's cost x 1.2 (first step: 0.002); if spent + estimate > max_rs, stop. Never pass max_rs.
    Return {'steps': n, 'spent': rs, 'stopped': 'done' or 'budget'}."""
    raise NotImplementedError


# ---------- E17 (M7.11) check the path ----------
def path_check(trace, expect):
    """TODO: trace = [{'tool': 'search', 'args': {...}}, ...]. expect may have: first_tool, tools_required (list),
    max_reads (read_page calls), no_repeats (same tool + same args twice). Return a list of problems ([] = pass)."""
    raise NotImplementedError


def checks():
    out = []

    def ok(name, fn):
        try:
            out.append((name, bool(fn())))
        except Exception:                 # not written yet, or it crashed: either way, not done
            out.append((name, False))

    def e12():
        new = shorten_first(REPLY)
        same_words = [w.strip(".,?").lower() for w in REPLY.split()] == [w.strip(".,?").lower() for w in new.split()]
        return same_words and all(r[3] for r in check_budget(run_turn(new)))
    ok("E12 first sentence short: the turn fits the 1-second budget, same words", e12)
    pairs = [("book for four at eight", "book for for at eighty"), ("cancel my booking", "cancel booking"),
             ("yes", "yes please"), ("a b c d", "a b c d")]
    ok("E13 my_wer matches voice/wer.py on 4 pairs", lambda: all(abs(my_wer(a, b) - wer(a, b)) < 1e-9 for a, b in pairs))

    def e14():
        line = confirm_line({"day": "saturday", "time": "8 pm", "people": 4})
        sents = [s for s in line.replace("?", "?|").replace(". ", ".|").split("|") if s.strip()]
        return all(x in line.lower() for x in ("saturday", "8 pm", "4")) and line.strip().endswith("?") \
            and len(sents) <= 2 and all(len(s.split()) < 15 for s in sents)
    ok("E14 confirm_line: every detail, short, ends with a question", e14)

    def e15():
        clock, calls = FakeClock(), []
        b = Breaker(fail_max=3, reset_after=30, clock=clock)
        def bad():
            calls.append(1)
            raise ConnectionError("down")
        for _ in range(3):
            try:
                b.call(bad)
            except ConnectionError:
                pass
        n = len(calls)
        try:
            b.call(bad)
            refused = False
        except RuntimeError:
            refused = True
        clock.advance(31)
        b.call(lambda: "ok")
        return b.state == "closed" and refused and n == 3 and len(calls) == 3
    ok("E15 breaker opens after 3, refuses without calling, closes after a good trial", e15)
    ok("E16 never passes the budget, stops cleanly", lambda: (lambda r: r["spent"] <= 0.05 and r["stopped"] == "budget")(
        run_with_budget([0.004, 0.006, 0.008, 0.010, 0.012, 0.014, 0.016], 0.05)))
    ok("E16 finishes when the budget is enough", lambda: run_with_budget([0.004, 0.006], 0.05)["stopped"] == "done")
    good = [{"tool": "search", "args": {"query": "solar"}}, {"tool": "read_page", "args": {"page_id": "p01"}}]
    bad = [{"tool": "read_page", "args": {"page_id": "p01"}}, {"tool": "read_page", "args": {"page_id": "p01"}}]
    exp = {"first_tool": "search", "tools_required": ["search", "read_page"], "max_reads": 1, "no_repeats": True}
    ok("E17 path_check passes a good trace and finds 4 problems in a bad one",
       lambda: path_check(good, exp) == [] and len(path_check(bad, exp)) == 4)
    return out


if __name__ == "__main__":
    for name, passed in checks():
        print(f"{'PASS' if passed else 'TODO'}  {name}")
