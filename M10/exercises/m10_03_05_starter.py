"""Exercises E4-E5 for M10.03-M10.05 (code parts).

    python3 exercises/m10_03_05_starter.py          # each check says PASS or TODO

E4 (M10.03)  plan_48h(tasks, hours): tasks = [(name, hours, priority)], priority 1 = must, 2 = should, 3 = nice.
             Keep 20% of the hours free for the README, video and surprises. Pick tasks by priority (then shortest
             first) while they fit in the remaining 80%. Return (picked names in the order picked, hours used).
E5 (M10.05)  estimate(per_day, peak_factor, latency_s, tokens_in, tokens_out, rs_per_m_in, rs_per_m_out):
             back-of-envelope numbers for a system design answer. Return a dict:
               peak_rps     = per_day / 86400 * peak_factor               (2 decimals)
               concurrent   = peak_rps * latency_s                          (Little's law, 2 decimals)
               rs_per_month = per_day * 30 * (tokens_in * rs_per_m_in + tokens_out * rs_per_m_out) / 1_000_000   (rounded)
"""


def plan_48h(tasks, hours):
    """TODO E4"""
    raise NotImplementedError


def estimate(per_day, peak_factor, latency_s, tokens_in, tokens_out, rs_per_m_in, rs_per_m_out):
    """TODO E5"""
    raise NotImplementedError


def _checks():
    out = []
    tasks = [("README + video", 3, 1), ("parse invoices", 6, 1), ("checks", 4, 1), ("summary", 3, 1), ("evals", 4, 1),
             ("tests", 4, 2), ("LLM fallback for photos", 10, 3), ("web UI", 8, 3)]
    try:
        out.append(("E4 musts first, nice-to-haves left out", plan_48h(tasks, 30) == (["README + video", "summary", "checks", "evals", "parse invoices", "tests"], 24)))
        out.append(("E4 a tiny budget", plan_48h([("a", 5, 1), ("b", 1, 2)], 5) == (["b"], 1)))
    except NotImplementedError:
        out.append(("E4 plan_48h", None))
    try:
        e = estimate(20000, 4, 3, 1500, 300, 13.95, 55.80)
        out.append(("E5 the support-bot example", e == {"peak_rps": 0.93, "concurrent": 2.78, "rs_per_month": 22599}))
    except NotImplementedError:
        out.append(("E5 estimate", None))
    return out


if __name__ == "__main__":
    for name, ok in _checks():
        print(("TODO" if ok is None else "PASS" if ok else "FAIL").ljust(5), name)
