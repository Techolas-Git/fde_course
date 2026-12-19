"""Self-check for the M8.21 graded mini (evals in CI). Reads your repo; runs nothing. Trainers use the same script,
then add the parts a script can't judge (the M8.21 Evals in CI Marking Guide, 20 points).

    python3 evals/check_ci_mini.py /path/to/your/repo
    python3 evals/check_ci_mini.py REPO --golden evals/golden.jsonl --thresholds evals/thresholds.json

Auto points: up to 17 of 20. "explain your CI" (3) is always the trainer's, and lines marked CHECK need a person:
open the red pull request link, read the judge-check numbers, read the README.
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

KEY = re.compile(r"(?i)(sk-[a-z0-9_-]{20,}|sk-ant-[a-z0-9_-]{10,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|"
                 r"AIza[0-9A-Za-z_-]{30,})")


ALLOW = ("course-", "change-me", "example", "not-a-real", "xxxx")       # same rules as security/secret_scan.py


def ignored(repo):
    f = repo / ".secretscanignore"
    return [l.strip() for l in f.read_text().splitlines() if l.strip() and not l.startswith("#")] if f.exists() else []


def find(repo, pattern):
    return sorted(p for p in repo.rglob(pattern) if ".git" not in p.parts and "node_modules" not in p.parts)


def load_cases(path):
    text = path.read_text()
    if path.suffix == ".jsonl":
        return [json.loads(l) for l in text.splitlines() if l.strip()]
    d = json.loads(text)
    return d.get("items", d) if isinstance(d, dict) else d


def check(repo, golden=None, thresholds=None):
    repo = Path(repo).resolve()
    rows = []                                                     # (part, points, max, note)
    wfs = find(repo, ".github/workflows/*.y*ml")
    runs, triggers, uses_secret, wf_text = [], set(), False, ""
    for w in wfs:
        wf_text += w.read_text()
        d = yaml.safe_load(w.read_text()) or {}
        on = d.get(True, d.get("on", {}))                         # YAML reads a bare `on:` key as True
        triggers |= set(on if isinstance(on, (list, dict)) else [on])
        for j in (d.get("jobs") or {}).values():
            for st in j.get("steps", []):
                runs.append(str(st.get("run", "")))
    uses_secret = "${{ secrets." in wf_text
    run_text = "\n".join(runs).lower()
    eval_step = bool(re.search(r"eval|golden|judge", run_text))
    p1 = (2 if "pull_request" in triggers else 0) + (2 if eval_step else 0)
    rows.append(("1 workflow runs on every PR", p1, 4,
                 f"{len(wfs)} workflow file(s); triggers {sorted(map(str, triggers)) or 'none'}; "
                 f"eval step {'found' if eval_step else 'NOT found'}"))
    th = Path(thresholds) if thresholds else next(iter(find(repo, "*threshold*.json")), None)
    has_base = bool(re.search(r"origin/|main|baseline|base_ref", run_text))
    p2 = (2 if th and th.exists() else 0) + (2 if has_base else 0)
    rows.append(("2 fails on a regression", p2, 4, f"thresholds: {th.relative_to(repo) if th else 'none'}; "
                 f"compare vs main: {'yes' if has_base else 'no'} · CHECK: a pull request that went red"))
    gs = find(repo, "*golden*.json*")
    named = [p for p in gs if str(p.relative_to(repo)) in wf_text or p.name in wf_text or "evals" in p.parts]
    g = Path(golden) if golden else next(iter(named or gs), None)
    cases = load_cases(g) if g and g.exists() else []
    hard = [c for c in cases if str(c.get("type", "")).lower() in ("safety", "unanswerable", "refuse", "refusal")
            or str(c.get("expect", "")).lower() == "refuse"]
    p3 = (2 if len(cases) >= 20 else 0) + (2 if len(hard) >= 3 else 0)
    rows.append(("3 golden set 20+ with safety/refusals", p3, 4,
                 f"{g.relative_to(repo) if g else 'none'}: {len(cases)} cases, {len(hard)} safety/refusal"))
    readme = "\n".join(p.read_text(errors="ignore") for p in find(repo, "README*")[:3])
    jc = find(repo, "*judge_check*")
    agree = re.search(r"(?i)agree\w*[^\n]{0,60}?(\d{1,2})\s*(/|of|out of)\s*(\d{1,2})", readme)
    p4 = (1 if jc else 0) + (2 if agree else 0)
    rows.append(("4 judge checked", p4, 3, f"judge check file: {'yes' if jc else 'no'}; agreement in README: "
                 f"{agree.group(0)[:40] if agree else 'not found'} · CHECK: the numbers are real"))
    leaks, skip = [], ignored(repo)
    for p in repo.rglob("*"):
        rel = str(p.relative_to(repo))
        if p.is_file() and ".git" not in p.parts and p.suffix in (".py", ".yml", ".yaml", ".json", ".md", ".env",
                                                                  ".toml", ".txt", ".sh", "") \
                and not any(rel.startswith(x) for x in skip):
            if any(not any(a in m.group(0).lower() for a in ALLOW) for m in KEY.finditer(p.read_text(errors="ignore"))):
                leaks.append(rel)
    cost = re.search(r"(?i)(ci cost|per (pr|pull request|run))[^\n]{0,80}(rs|₹)\s?\d", readme)
    p5 = (1 if (uses_secret or "judge: course" in readme.lower()) and not leaks else 0) + (1 if cost else 0)
    rows.append(("5 secrets + capped key + CI cost", p5, 2,
                 ("KEY FOUND in " + ", ".join(leaks[:3]) if leaks else "no keys in files") +
                 f"; secrets used: {'yes' if uses_secret else 'no'}; CI cost in README: {'yes' if cost else 'no'}"
                 " · CHECK: the key has a spending cap"))
    rows.append(("6 explain your CI (trainer)", 0, 3, "4-minute check in M8.21"))
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--golden")
    ap.add_argument("--thresholds")
    a = ap.parse_args()
    rows = check(a.repo, a.golden, a.thresholds)
    for part, pts, mx, note in rows:
        print(f"{part:<38} {pts:>2}/{mx}  {note}")
    auto = sum(r[1] for r in rows)
    print(f"\nAuto points {auto}/17. The trainer adds 'explain your CI' (3) and confirms every CHECK.")
