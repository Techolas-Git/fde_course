"""Golden dataset coverage check (M6.13). Run it on your draft BEFORE the expert session, and again after.

  python3 eval/coverage.py data/travel_eval/golden_kochi_draft.json
  python3 eval/coverage.py data/travel_eval/golden_kochi_v1.json

Checks: size (40-60), each question type present in roughly the right share, unanswerable questions (or refusals
are never tested), more than one language, every answerable question has an expected answer AND a source,
no duplicates, how many sources the set covers, and whether an expert has signed it off.
"""
import json, re, sys
from collections import Counter

TARGET = {"easy": 0.25, "hard": 0.20, "multi_step": 0.10, "manglish": 0.08, "hindi": 0.04, "unanswerable": 0.10,
          "tricky": 0.08}            # rough shares; your client's questions decide the final mix


def check(path):
    g = json.load(open(path))
    items, meta = g["items"], g["meta"]
    n = len(items)
    types = Counter(x["type"] for x in items)
    problems = []
    print(f"{meta['name']} v{meta['version']}: {n} questions")
    if not 40 <= n <= 60:
        problems.append(f"size {n}: aim for 40-60")
    print(f"  {'type':14} {'have':>5} {'aim for':>8}")
    for t, share in TARGET.items():
        want = round(share * max(n, 40))
        have = types.get(t, 0)
        flag = "  <- add" if have < max(1, want // 2) else ""
        print(f"  {t:14} {have:5} {want:8}{flag}")
        if flag:
            problems.append(f"too few '{t}' questions ({have}, aim for about {want})")
    missing = [x["id"] for x in items if x["type"] != "unanswerable" and not re.search(r"(?i)refuse", x["expected"])
               and (not x["sources"] or not x["expected"])]
    if missing:
        problems.append(f"no source or expected answer: {', '.join(missing)}")
    seen = Counter((re.sub(r"\W+", " ", x["q"].lower()).strip(), x.get("user")) for x in items)   # same question, other user = OK
    dups = [q for (q, _), c in seen.items() if c > 1]
    if dups:
        problems.append(f"duplicates: {dups}")
    docs = {s["doc"] for x in items for s in x["sources"]}
    print(f"  sources covered: {len(docs)} documents")
    signed = meta.get("signed_off_by", "")
    if not signed or "not yet" in signed:
        problems.append("not signed off by an expert yet")
    print("Problems:" if problems else "No problems found.")
    for p in problems:
        print(f"  - {p}")
    return problems


if __name__ == "__main__":
    check(sys.argv[1])
