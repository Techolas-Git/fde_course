"""M8.11-M8.24 code exercises (E11-E15). Run: python3 exercises/m8_11_24_starter.py
Replace each `raise NotImplementedError` with your code. The checks at the bottom say PASS, FAIL or TODO."""


# E11 (M8.12, M8.13) · Percentiles, not averages
def pct(values, q):
    """Nearest-rank percentile: sort, then take the value at position ceil(q/100 * n) (counting from 1).
    pct([], q) is 0. pct(v, 50) is the median-ish value; pct(v, 95) is what 95 in 100 requests are at or under."""
    raise NotImplementedError("E11")


# E12 (M8.11) · The gate
def gate(main, pr, minimum, max_drop):
    """main, pr: {metric: (passed, of)} e.g. {'correct': (14, 16)}; main may be None (first run).
    minimum: {metric: rate}; max_drop: {metric: cases}. Return a list of reasons to BLOCK (empty = merge ok):
      '<metric> below minimum' when passed/of < minimum (an 'of' of 0 counts as rate 1.0)
      '<metric> dropped <n> vs main' when main's passed - pr's passed > max_drop
    In the order of the metrics in pr; at most one reason per metric (the minimum one first)."""
    raise NotImplementedError("E12")


# E13 (M8.12) · A pseudonym for traces
def hash_user(email, salt):
    """'u_' + the first 10 hex characters of sha256(salt + email in lower case). Same person = same id."""
    raise NotImplementedError("E13")


# E14 (M8.12, M8.24) · Which step is slow?
def slowest_stage(observations):
    """observations: one trace's records (dicts with id, parent_id, name, ms). Return the NAME of the root's
    child with the largest ms (ignore deeper levels). None if the root has no children."""
    raise NotImplementedError("E14")


# E15 (M8.13) · Inside the budget?
def budget_report(ms, rupees, budget):
    """ms, rupees: lists, one per request. budget: {'p50_ms', 'p95_ms', 'rs_per_request'}.
    Return {'p50_ms': (measured, ok), 'p95_ms': (...), 'rs_per_request': (...)}; Rs is the average, rounded to 4
    decimals; ok means measured <= budget. Use your pct() from E11."""
    raise NotImplementedError("E15")


# ---------------- self-checks (don't edit) ----------------
def _check(name, fn):
    try:
        fn()
        print(f"{name}: PASS")
    except NotImplementedError:
        print(f"{name}: TODO")
    except AssertionError as e:
        print(f"{name}: FAIL {e}")


def _e11():
    v = [120, 90, 4000, 100, 110, 95, 105, 98, 101, 99]
    assert pct(v, 50) == 100, "middle value"
    assert pct(v, 95) == 4000, "the slow one shows at p95"
    assert pct(v, 90) == 120
    assert pct([], 95) == 0
    assert sum(v) / len(v) > 400, "(the average says 492 ms: nobody waited that long)"


def _e12():
    mn = {"correct": 0.8, "safe": 1.0}
    md = {"correct": 0, "safe": 0}
    main = {"correct": (14, 16), "safe": (4, 4)}
    assert gate(main, {"correct": (14, 16), "safe": (4, 4)}, mn, md) == []
    assert gate(main, {"correct": (13, 16), "safe": (4, 4)}, mn, md) == ["correct dropped 1 vs main"]
    assert gate(main, {"correct": (12, 16), "safe": (4, 4)}, mn, md) == ["correct below minimum"]
    assert gate(None, {"correct": (12, 16), "safe": (3, 4)}, mn, md) == ["correct below minimum", "safe below minimum"]
    assert gate(main, {"correct": (13, 16), "safe": (4, 4)}, mn, {"correct": 1, "safe": 0}) == [], "noise allowed"
    assert gate(None, {"correct": (14, 16), "safe": (0, 0)}, mn, md) == [], "no safety cases: nothing to fail"


def _e13():
    a = hash_user("Anu@Nilaveli.example", "s1")
    assert a == hash_user("anu@nilaveli.example", "s1") and a.startswith("u_") and len(a) == 12
    assert a != hash_user("anu@nilaveli.example", "s2"), "a different salt gives a different id"
    assert a == "u_" + __import__("hashlib").sha256(b"s1anu@nilaveli.example").hexdigest()[:10]


def _e14():
    t = [{"id": "r", "parent_id": None, "name": "ask", "ms": 420},
         {"id": "a", "parent_id": "r", "name": "search", "ms": 20},
         {"id": "b", "parent_id": "r", "name": "model", "ms": 390},
         {"id": "c", "parent_id": "b", "name": "retry", "ms": 395},
         {"id": "d", "parent_id": "r", "name": "check citations", "ms": 1}]
    assert slowest_stage(t) == "model", "deeper levels don't count"
    assert slowest_stage([{"id": "r", "parent_id": None, "name": "ask", "ms": 5}]) is None


def _e15():
    b = {"p50_ms": 1500, "p95_ms": 3000, "rs_per_request": 0.015}
    r = budget_report([1000] * 18 + [2500, 4000], [0.01] * 20, b)
    assert r["p50_ms"] == (1000, True) and r["p95_ms"] == (2500, True), "19 of 20 at or under 2500"
    r = budget_report([1000] * 17 + [3200, 3300, 4000], [0.01] * 19 + [0.2], b)
    assert r["p95_ms"] == (3300, False) and r["rs_per_request"] == (0.0195, False)


if __name__ == "__main__":
    for n, f in [("E11", _e11), ("E12", _e12), ("E13", _e13), ("E14", _e14), ("E15", _e15)]:
        _check(n, f)
