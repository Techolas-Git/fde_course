"""Exercises E1-E3 for M10.01-M10.02 (code parts; the rest are in the Exercises docs).

    python3 exercises/m10_01_02_starter.py          # each check says PASS or TODO

E1 (M10.01)  bullet_problems(line): return a list of problems with one resume bullet: "vague verb" if it contains
             any of VAGUE (case-insensitive), and "no number" if it has no digit. [] for a good bullet.
E2 (M10.01)  personal_data(text): return the names of the kinds found, in this order: "aadhaar" (12 digits, maybe in
             groups of 4), "date of birth" ("date of birth" or "dob"), "marital status". Case-insensitive.
E3 (M10.02)  missing_parts(md, parts): which of the required case-study parts have no "## " heading starting with
             the part's first 12 characters (case-insensitive)? Return them in the order given.
"""
VAGUE = ["worked on", "responsible for", "helped with", "involved in"]


def bullet_problems(line):
    """TODO E1"""
    raise NotImplementedError


def personal_data(text):
    """TODO E2"""
    raise NotImplementedError


def missing_parts(md, parts):
    """TODO E3"""
    raise NotImplementedError


def _checks():
    out = []
    try:
        out.append(("E1 a vague bullet", bullet_problems("Worked on the backend") == ["vague verb", "no number"]))
        out.append(("E1 a good bullet", bullet_problems("Cut failed jobs from 40 to 6 a month") == []))
    except NotImplementedError:
        out.append(("E1 bullet_problems", None))
    try:
        out.append(("E2 all three", personal_data("DOB: 1 Jan 2004 · Aadhaar 1234 5678 9012 · Marital status: single") == ["aadhaar", "date of birth", "marital status"]))
        out.append(("E2 a phone is not an Aadhaar", personal_data("+91 90000 00001") == []))
    except NotImplementedError:
        out.append(("E2 personal_data", None))
    try:
        parts = ["The customer and the problem", "Constraints", "Outcome"]
        out.append(("E3 one missing", missing_parts("## The customer and the problem\nx\n## Outcome\n4 of 5", parts) == ["Constraints"]))
        out.append(("E3 none missing", missing_parts("## the customer and the problem\n## constraints\n## outcome", parts) == []))
    except NotImplementedError:
        out.append(("E3 missing_parts", None))
    return out


if __name__ == "__main__":
    for name, ok in _checks():
        print(("TODO" if ok is None else "PASS" if ok else "FAIL").ljust(5), name)
