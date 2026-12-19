"""Score your own project against the 100-point rubric + the 10-point memo, and find your 3 biggest gaps.

Fill in tools/self_score.csv (one row per criterion: your score and your evidence), then run:
    python tools/self_score.py tools/self_score.csv
Be strict with yourself: a trainer will check the evidence column.
"""
import csv
import sys

RUBRIC = {  # criterion: max points (from the course outline)
    "Working functionality": 25,
    "Evaluation and results": 20,
    "Code quality and tests": 15,
    "Deployment and documentation": 15,
    "Demo and explanation": 15,
    "Customer outcome and writing": 10,
}
MEMO = {"Findings clear and true": 3, "Actionable recommendations": 3, "Limits stated honestly": 2, "1 page, plain, in rupees": 2}


def band(total):
    if total >= 85:
        return "Distinction (85+)"
    if total >= 70:
        return "Merit (70–84)"
    if total >= 60:
        return "Pass (60–69)"
    return "Below 60: one resubmission"


def main(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    scores = {r["criterion"].strip(): (float(r["score"]), r.get("evidence", "").strip()) for r in rows}
    missing = [c for c in list(RUBRIC) + list(MEMO) if c not in scores]
    if missing:
        sys.exit(f"Missing rows in {path}: {missing}")
    for c, mx in {**RUBRIC, **MEMO}.items():
        if not 0 <= scores[c][0] <= mx:
            sys.exit(f"{c}: score {scores[c][0]} is outside 0–{mx}")

    print("PROJECT (100 points)")
    gaps = []
    for c, mx in RUBRIC.items():
        s, ev = scores[c]
        gaps.append((mx - s, c, ev))
        print(f"  {c:<32} {s:>4.0f} / {mx:<3}  {'(no evidence!)' if not ev else ''}")
    total = sum(scores[c][0] for c in RUBRIC)
    print(f"  {'TOTAL':<32} {total:>4.0f} / 100  →  {band(total)}")

    print("\nFINDINGS MEMO (10 points)")
    for c, mx in MEMO.items():
        s, ev = scores[c]
        gaps.append((mx - s, "Memo: " + c, ev))
        print(f"  {c:<32} {s:>4.0f} / {mx}")
    print(f"  {'TOTAL':<32} {sum(scores[c][0] for c in MEMO):>4.0f} / 10")

    print("\nYOUR 3 BIGGEST GAPS (most points lost first): fix these before the code freeze (F3.28)")
    for i, (lost, c, ev) in enumerate(sorted(gaps, key=lambda g: (-g[0], g[1]))[:3], 1):
        print(f"  {i}. {c}: {lost:.0f} points to win back")
        if ev:
            print(f"     you wrote: {ev}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "tools/self_score.csv")
