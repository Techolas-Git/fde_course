"""Exercises E6-E8 for M9.03-M9.07 (code parts; the rest are written, in the Exercises docs).

    python3 exercises/m9_03_07_starter.py          # each check says PASS or TODO

E6 (M9.03)  findings(notes_md): from interview notes ("- [theme] text" under "## P1 · ..." headings), return the
            themes raised by AT LEAST TWO different people, most people first: [(theme, [people]), ...]
E7 (M9.04)  check_scoping(md): what's missing from a scoping doc? The nine section headings, and at least one
            success-metric table row with a baseline, a target and how it's measured. Return a list of problems.
E8 (M9.07)  check_status(md): a status update needs Done, Next, Blockers (or risks) and Decision needed; at most
            250 words; at least one number. Return a list of problems ([] = ready to send).
"""
import re  # noqa: F401
from pathlib import Path

M9 = Path(__file__).resolve().parents[1]
SECTIONS = ["Problem", "Users", "Success metrics", "In scope", "Out of scope", "Data and privacy", "Risks", "Plan", "What we need"]


def findings(notes_md):
    """TODO E6"""
    raise NotImplementedError


def check_scoping(md):
    """TODO E7: for each name in SECTIONS, a markdown heading (##) must contain it (case-insensitive) ->
    otherwise 'missing section: <name>'. Then find table rows under the Success metrics heading: at least one
    row whose cells include a baseline, a target and a 'how measured' cell that are not empty -> otherwise
    'no measurable metric'."""
    raise NotImplementedError


def check_status(md):
    """TODO E8: problems among 'missing: Done', 'missing: Next', 'missing: Blockers', 'missing: Decision needed',
    'too long (N words)', 'no numbers'. Blockers may be written 'Blockers / risks' or 'Risks'."""
    raise NotImplementedError


def _checks():
    S = M9 / "sample_capstone" / "docs"
    out = []
    try:
        f = findings((S / "interviews" / "NOTES.md").read_text())
        out.append(("E6 slow-replies raised by all four", f[0] == ("slow-replies", ["P1", "P2", "P3", "P4"])))
        out.append(("E6 single-person themes dropped", "parents" not in dict(f) and "brochure" in dict(f)))
    except NotImplementedError:
        out.append(("E6 findings", None))
    try:
        out.append(("E7 excellent scoping doc passes", check_scoping((S / "excellent" / "SCOPING_DOC.md").read_text()) == []))
        bad = check_scoping((S / "average" / "SCOPING_DOC.md").read_text())
        out.append(("E7 average doc: no measurable metric", "no measurable metric" in bad and "missing section: Risks" in bad))
    except NotImplementedError:
        out.append(("E7 check_scoping", None))
    try:
        out.append(("E8 excellent status update passes", check_status((S / "excellent" / "STATUS_UPDATE_1.md").read_text()) == []))
        out.append(("E8 vague update fails", set(check_status("All good, working hard!")) >= {"missing: Done", "no numbers"}))
    except NotImplementedError:
        out.append(("E8 check_status", None))
    return out


if __name__ == "__main__":
    for name, ok in _checks():
        print(f"{'TODO' if ok is None else 'PASS' if ok else 'FAIL'}  {name}")
