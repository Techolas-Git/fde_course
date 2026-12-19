"""Score the capstone (M9.15): 80 from the trainers' rubric + 20 from the stakeholder's form (D4),
then a team member's individual factor (D7). Bands as in the M9 brief.

    python3 sample_capstone/feedback.py"""
import json
from pathlib import Path

HERE = Path(__file__).parent
RUBRIC = {"excellent": 71, "average": 41, "weak": 17}     # docs/RUBRIC_SCORES.md


def form_score(scores):
    assert len(scores) == 5 and all(0 <= s <= 4 for s in scores)
    return sum(scores)


def band(total):
    return "distinction" if total >= 85 else "merit" if total >= 70 else "pass" if total >= 60 else "resubmission"


def capstone(rubric80, form20, factor=1.0):
    assert 0 <= rubric80 <= 80 and 0 <= form20 <= 20 and 0.8 <= factor <= 1.0
    team = rubric80 + form20
    return team, round(team * factor)


def main():
    forms = json.loads((HERE / "docs" / "feedback" / "forms.json").read_text())
    for v in ("excellent", "average", "weak"):
        f = form_score(forms[v]["scores"])
        team, _ = capstone(RUBRIC[v], f)
        print(f"{v:9} rubric {RUBRIC[v]}/80 + stakeholder {f}/20 = {team}/100 · {band(team)}")
    team, me = capstone(71, 18, 0.9)
    print(f"\nIndividual factor 0.9 on the excellent team (evidence: Git history, peer review, mentor check): {me}/100 · {band(me)}")


if __name__ == "__main__":
    main()
