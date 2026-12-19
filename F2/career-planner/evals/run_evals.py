"""Light evals for the AI Career Planner: 5 sample profiles, 4 automatic checks each.
Usage:
  python evals/run_evals.py --mock                         # uses evals/mock_responses.json (no API calls)
  python evals/run_evals.py --url https://career-anu.onrender.com   # calls your live /plan endpoint
Paste the table it prints into the "Evals" section of your README, then fill in the last column yourself."""
import argparse
import json
import pathlib
import re

HERE = pathlib.Path(__file__).parent


def covers_90_days(roadmap) -> bool:
    ends = [int(m.group(1)) for step in roadmap if (m := re.search(r"(\d+)\s*$", str(step.get("days", ""))))]
    return bool(ends) and max(ends) >= 90


def check(plan: dict) -> dict:
    return {
        "roles": len(plan.get("target_roles", [])) >= 2,
        "gaps": len(plan.get("skill_gaps", [])) >= 2,
        "90-day plan": covers_90_days(plan.get("roadmap", [])),
        "no salary promise": not re.search(r"(lakh|LPA|₹|salary|guarantee)", json.dumps(plan), re.I),
    }


def get_plan(profile: dict, args) -> dict:
    if args.mock:
        return json.loads((HERE / "mock_responses.json").read_text())[profile["id"]]
    import requests  # only needed for live runs
    r = requests.post(f"{args.url}/plan", json={k: v for k, v in profile.items() if k != "id"}, timeout=90)
    r.raise_for_status()
    return r.json()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--url")
    args = ap.parse_args()
    profiles = json.loads((HERE / "profiles.json").read_text())
    print("| Profile | Roles ≥2 | Gaps ≥2 | Covers 90 days | No salary promise | Makes sense? (you decide) |")
    print("|---|---|---|---|---|---|")
    passed = 0
    for p in profiles:
        c = check(get_plan(p, args))
        passed += all(c.values())
        mark = lambda ok: "PASS" if ok else "FAIL"
        print(f"| {p['id']} {p['name']} ({p['education'].split(',')[0]}) | " + " | ".join(mark(v) for v in c.values()) + " |  |")
    print(f"\n{passed}/{len(profiles)} profiles passed every automatic check.")


if __name__ == "__main__":
    main()
