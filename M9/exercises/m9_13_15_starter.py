"""Exercises E13-E15 for M9.13-M9.15 (code parts; the rest are in the Exercises docs).

    python3 exercises/m9_13_15_starter.py          # each check says PASS or TODO

E13 (M9.13)  missing_sections(md, required): which required section names (case-insensitive) appear in NO
             markdown heading of md? Return them in the order given.
E14 (M9.14)  metric_rows(signed, results): signed = {metric: (target_number, "higher"|"lower")}, results =
             {metric: number or None}. Return [(metric, target, result, verdict)] in signed's order, where verdict is
             "met", "missed" or "not yet" (result None). "lower" means the result must be <= target.
E15 (M9.15)  capstone_grade(rubric80, form_scores, factor=1.0): form_scores = five 0-4 scores (the stakeholder form).
             Return (team_total, individual_total rounded, band) with bands 85+ distinction, 70+ merit, 60+ pass,
             else resubmission (band from the individual total).
"""
from pathlib import Path

M9 = Path(__file__).resolve().parents[1]


def missing_sections(md, required):
    """TODO E13"""
    raise NotImplementedError


def metric_rows(signed, results):
    """TODO E14"""
    raise NotImplementedError


def capstone_grade(rubric80, form_scores, factor=1.0):
    """TODO E15"""
    raise NotImplementedError


def _checks():
    out = []
    try:
        weak = (M9 / "sample_capstone/docs/weak/HANDOVER.md").read_text()
        good = (M9 / "sample_capstone/docs/excellent/HANDOVER.md").read_text()
        req = ["What was built", "How to run", "Costs", "Known limits", "Access transferred"]
        out.append(("E13 the excellent handover has every section", missing_sections(good, req) == []))
        out.append(("E13 the weak handover misses all five", missing_sections(weak, req) == req))
    except NotImplementedError:
        out.append(("E13 missing_sections", None))
    try:
        signed = {"M2": (0.90, "higher"), "M4": (0, "lower"), "M6": (0.18, "higher")}
        r = metric_rows(signed, {"M2": 0.95, "M4": 1, "M6": None})
        out.append(("E14 met, missed, not yet", [x[3] for x in r] == ["met", "missed", "not yet"] and r[0][:3] == ("M2", 0.90, 0.95)))
    except NotImplementedError:
        out.append(("E14 metric_rows", None))
    try:
        out.append(("E15 the excellent sample", capstone_grade(71, [4, 4, 4, 3, 3]) == (89, 89, "distinction")))
        out.append(("E15 an individual factor of 0.9", capstone_grade(71, [4, 4, 4, 3, 3], 0.9) == (89, 80, "merit")))
    except NotImplementedError:
        out.append(("E15 capstone_grade", None))
    return out


if __name__ == "__main__":
    for name, ok in _checks():
        print(("TODO" if ok is None else "PASS" if ok else "FAIL").ljust(5), name)
