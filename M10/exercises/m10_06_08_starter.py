"""Exercises E6-E7 for M10.06-M10.08 (code parts).

    python3 exercises/m10_06_08_starter.py          # each check says PASS or TODO

E6 (M10.06)  star_check(story): story is a dict with keys "situation", "task", "action", "result" (strings).
             Return a sorted list of problems, using these names:
               "missing <part>"     any of the four parts empty or missing
               "action says we"     the action has "we" but never "I" (whole words, any case): say what YOU did
               "result has no number"  the result has no digit
               "too long"           more than 160 words in all (a STAR answer is about 2 minutes)
E7 (M10.08)  first_bad(commits, is_good): commits are oldest to newest; the first is good and the last is bad.
             Find the first bad commit by halving (like git bisect), calling is_good() as few times as you can.
             Return (first_bad_commit, number_of_is_good_calls).
"""


def star_check(story):
    """TODO E6"""
    raise NotImplementedError


def first_bad(commits, is_good):
    """TODO E7"""
    raise NotImplementedError


def _checks():
    out = []
    weak = {"situation": "Our team built a chatbot.", "task": "", "action": "We used RAG and we fixed bugs.", "result": "It worked well."}
    good = {"situation": "The course-made admissions assistant gave wrong fees for 3 of 40 golden questions.",
            "task": "I owned the retrieval part and had one day to fix it before the demo.",
            "action": "I traced the 3 cases, found the fee table was split across chunks, and I changed chunking to keep tables whole.",
            "result": "Fee answers went from 37/40 to 40/40 on the golden set, and I added the 3 cases as regression tests."}
    try:
        out.append(("E6 a weak story", star_check(weak) == ["action says we", "missing task", "result has no number"]))
        out.append(("E6 a good story", star_check(good) == []))
        out.append(("E6 too long", star_check({**good, "action": "I " + "word " * 160}) == ["too long"]))
    except NotImplementedError:
        out.append(("E6 star_check", None))
    try:
        commits = [f"c{i:02d}" for i in range(1, 17)]
        bad_from = 11
        out.append(("E7 16 commits, bad from c11", first_bad(commits, lambda c: int(c[1:]) < bad_from) == ("c11", 4)))
        out.append(("E7 only the last is bad", first_bad(["a", "b"], lambda c: c == "a") == ("b", 0)))
    except NotImplementedError:
        out.append(("E7 first_bad", None))
    return out


if __name__ == "__main__":
    for name, ok in _checks():
        print(("TODO" if ok is None else "PASS" if ok else "FAIL").ljust(5), name)
