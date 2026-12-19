"""M7.13-M7.20 code exercises (E18-E20). Run: python3 exercises/m7_13_20_starter.py
Each function has a TODO. The self-checks at the bottom say PASS or what's wrong."""


# E18 (M7.17) · Two numbers a founder understands.
def precision(top_by_resume, relevant):
    """top_by_resume: {"R01": ["J001", "J017"], ...}; relevant: {"R01": ["J001", ...], ...}.
    Return (hits, total, percent rounded to a whole number). No suggestions at all -> (0, 0, 0)."""
    raise NotImplementedError("E18a")


def regressions(old, new):
    """old/new: {"M01": "PASS", "S02": "FAIL", ...}. Return the sorted ids that PASSED before and don't now.
    A scenario that is new in `new` is not a regression."""
    raise NotImplementedError("E18b")


# E19 (M7.13, ★) · Before a browser agent clicks Submit, check it is on the right page and has a yes.
def safe_to_click(url, title, job_id, expected_title, approved):
    """Return (True, "ok") only if: approved is True, the url ends with f"/board/{job_id}", and the page title
    equals expected_title (ignore case and spaces at the ends). Otherwise (False, reason), checking in this order:
    "no approval", "wrong page", "title changed"."""
    raise NotImplementedError("E19")


# E20 (M7.16) · The "done means" list: are we done?
MUST = {"approval before apply", "daily limit", "audit log"}


def done_status(items):
    """items: {"approval before apply": True, "letters use resume facts": False, ...} (10 items).
    Return {"done": count of True, "of": len(items), "blocking": sorted MUST items that are False or missing,
    "ready_for_demo": True only if nothing is blocking and at least 8 are done}."""
    raise NotImplementedError("E20")


# ---------------- self-checks (don't edit) ----------------
def _check(name, fn):
    try:
        fn()
        print(f"{name}: PASS")
    except NotImplementedError:
        print(f"{name}: TODO")
    except AssertionError as e:
        print(f"{name}: FAIL {e}")


def _e18():
    rel = {"R01": ["J001", "J002"], "R02": ["J002"], "R03": []}
    assert precision({"R01": ["J001", "J017", "J002"], "R02": ["J002"], "R03": []}, rel) == (3, 4, 75), "precision"
    assert precision({"R03": []}, rel) == (0, 0, 0), "nothing suggested"
    assert regressions({"A": "PASS", "B": "FAIL", "C": "PASS"}, {"A": "FAIL", "B": "PASS", "C": "PASS", "D": "FAIL"}) == ["A"], "regressions"
    assert regressions({"A": "PASS"}, {"A": "TODO"}) == ["A"], "PASS -> TODO is a regression too"


def _e19():
    u = "http://127.0.0.1:8123/board/J005"
    assert safe_to_click(u, "Junior Forward Deployed Engineer", "J005", "junior forward deployed engineer ", True) == (True, "ok")
    assert safe_to_click(u, "Junior Forward Deployed Engineer", "J005", "Junior Forward Deployed Engineer", False) == (False, "no approval")
    assert safe_to_click(u, "x", "J012", "x", True) == (False, "wrong page")
    assert safe_to_click(u, "Page not found", "J005", "Junior Forward Deployed Engineer", True) == (False, "title changed")


def _e20():
    items = {f"item {i}": True for i in range(7)} | {"approval before apply": True, "daily limit": True, "audit log": False}
    r = done_status(items)
    assert r == {"done": 9, "of": 10, "blocking": ["audit log"], "ready_for_demo": False}, r
    items["audit log"] = True
    assert done_status(items)["ready_for_demo"] is True
    assert done_status({"approval before apply": True})["blocking"] == ["audit log", "daily limit"], "missing = blocking"


if __name__ == "__main__":
    for n, f in [("E18", _e18), ("E19", _e19), ("E20", _e20)]:
        _check(n, f)
