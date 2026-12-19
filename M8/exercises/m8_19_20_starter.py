"""M8.19-M8.20 code exercises (E21-E23). Run: python3 exercises/m8_19_20_starter.py
Replace each `raise NotImplementedError` with your code. The checks at the bottom say PASS, FAIL or TODO."""


# E21 (M8.20) · Who is really using it?
def adoption(invited, questions_per_user, active_min=3):
    """invited: list of user codes. questions_per_user: {user code: questions asked in the week}.
    Return {'invited': n, 'tried': users with 1+ question, 'active': users with active_min+ questions,
            'active_share': active / invited rounded to 2 decimals (0.0 if nobody was invited)}.
    Only invited users count: ignore any code in questions_per_user that wasn't invited."""
    raise NotImplementedError("E21")


# E22 (M8.26) · First guess at severity
def severity(report):
    """A user's report (text) -> 'S1' | 'S2' | 'S3' | 'S4', first match wins (case does not matter):
      S1: 'someone else', 'another person', 'my data', 'leak'      (maybe another person's data)
      S2: 'wrong', 'incorrect', 'but my', 'error', 'try again'      (a wrong answer, or errors)
      S3: "can't find", 'refused', 'blocked', 'only asked'          (one kind of question fails)
      S4: anything else (slow, long, a wish)"""
    raise NotImplementedError("E22")


# E23 (M8.19, M8.20) · Did the change help?
def before_after(events, change_time, wanted):
    """events: [(iso time string, outcome)], outcome one of 'answered', 'refused', 'blocked', 'error'.
    change_time: iso string. wanted: the outcome the change was meant to increase.
    Return (before_rate, after_rate, verdict): rates = share of events with outcome == wanted, rounded to 2
    (None when there are no events on that side). verdict: 'too few to tell' if either side has fewer than 5
    events, else 'better' / 'worse' / 'same' (same = within 0.05). ISO strings in one time zone compare as text."""
    raise NotImplementedError("E23")


# ---------------- self-checks (don't edit) ----------------
def _check(name, fn):
    try:
        fn()
        print(f"{name}: PASS")
    except NotImplementedError:
        print(f"{name}: TODO")
    except AssertionError as e:
        print(f"{name}: FAIL {e}")


def _e21():
    inv = ["u1", "u2", "u3", "u4"]
    assert adoption(inv, {"u1": 9, "u2": 2, "u3": 3, "x9": 40}) == {"invited": 4, "tried": 3, "active": 2, "active_share": 0.5}
    assert adoption([], {}) == {"invited": 0, "tried": 0, "active": 0, "active_share": 0.0}
    assert adoption(inv, {"u1": 1}, active_min=1)["active"] == 1


def _e22():
    assert severity("it showed me someone else's leave balance") == "S1"
    assert severity("Answer was WRONG about casual leave") == "S2"
    assert severity("assistant is busy, try again") == "S2"
    assert severity("I only asked how to cancel") == "S3"
    assert severity("too long") == "S4"
    assert severity("wrong person's data leak") == "S1", "S1 is checked first"


def _e23():
    ev = [("2027-01-11T10:00", "refused")] * 6 + [("2027-01-12T12:00", "answered")] * 5 + [("2027-01-12T13:00", "refused")]
    assert before_after(ev, "2027-01-12T11:00", "answered") == (0.0, 0.83, "better")
    assert before_after(ev[:3] + ev[6:], "2027-01-12T11:00", "answered")[2] == "too few to tell"
    assert before_after([], "2027-01-12T11:00", "answered") == (None, None, "too few to tell")
    same = [("2027-01-11T10:00", "answered")] * 5 + [("2027-01-13T10:00", "answered")] * 5
    assert before_after(same, "2027-01-12T00:00", "answered") == (1.0, 1.0, "same")


if __name__ == "__main__":
    for n, f in [("E21", _e21), ("E22", _e22), ("E23", _e23)]:
        _check(n, f)
