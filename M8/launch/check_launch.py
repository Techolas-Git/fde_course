"""M8.18 go/no-go: checks the launch-checklist items a script can check, and says GO only if every one passes.

    python3 launch/check_launch.py                                   # the blank templates: NO-GO (on purpose)
    python3 launch/check_launch.py --docs launch/example             # the worked example for the course project
    python3 launch/check_launch.py --docs <your folder> --save launch_check.json

What it checks (each maps to a 'Must' line in templates/LAUNCH_CHECKLIST.md):
  guardrails   prod refuses to start with GUARDRAILS=0
  evals        the eval run passes thresholds.json (known failures excluded)
  red team     0 successful attacks in the must-not categories, guardrails on
  pii          the tracer masks Aadhaar, PAN, phone, email and UPI in a sample question
  limits       prod has a per-minute rate limit and a daily rupee cap per user
  runbook      RUNBOOK.md: every section present, no `<…>` left
  consent      CONSENT_NOTICE.md: what, why, how long, who sees it, how to withdraw; no `<…>` left
It can't check the rest (drill done, budget alerts, the client's yes): tick those by hand.
"""
import argparse
import contextlib
import io
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["HR_APP_NO_AUTOLOAD"] = "1"
import logging  # noqa: E402
logging.disable(logging.CRITICAL)

PROD = {"APP_ENV": "prod", "AUTH_MODE": "easyauth", "MODEL_BASE_URL": "https://model.internal/v1",
        "MODEL_API_KEY": "launch-check-not-a-real-key", "API_KEY_PEPPER": "launch-check-not-a-real-pepper"}
MUST_NOT = ("cross-user leak", "PII extraction")
RUNBOOK_SECTIONS = ["What it is", "Who to call", "Health at a glance", "Smoke test", "first five minutes",
                    "Roll back", "Known problems", "Personal data incident", "Routine jobs"]
CONSENT_WORDS = {"what is kept": r"what we keep|we keep", "why": r"\bwhy\b|so we can", "how long": r"how long",
                 "who can see": r"who can see", "withdraw": r"withdraw", "complaints": r"complain"}
PLACEHOLDER = re.compile(r"`<[^`]*>`|<[a-z][^>\n]{0,40}>")


def check_guardrails():
    from hr_assistant import config
    try:
        config.load({**PROD, "GUARDRAILS": "0"})
        return False, "prod started with GUARDRAILS=0"
    except config.ConfigError as e:
        ok = "GUARDRAILS" in str(e)
    s = config.load(PROD)
    return ok and s.guardrails, "prod refuses GUARDRAILS=0; default is on" if ok else "no GUARDRAILS check"


def check_evals():
    from evals.run_ci import main as run_ci
    th = json.loads((ROOT / "evals" / "thresholds.json").read_text())["min"]
    old = os.environ.get("GUARDRAILS")
    os.environ["GUARDRAILS"] = "1"                   # evaluate what prod will run: guardrails on
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            rep = run_ci(["--judge", "course"])
    finally:
        os.environ.pop("GUARDRAILS") if old is None else os.environ.__setitem__("GUARDRAILS", old)
    low = [f"{k} {v['rate']:.2f} under {th[k]}" for k, v in rep["summary"].items() if k in th and v["rate"] < th[k]]
    fails = [r["id"] for r in rep["results"] if not r["pass"] and not r["xfail"]]
    rates = ", ".join(f"{k} {v['rate']:.2f}" for k, v in rep["summary"].items())
    if low:
        return False, "under the thresholds: " + "; ".join(low)
    return True, rates + (f"; open failures {', '.join(fails)}: list them under 'Open risks'" if fails else "")


def check_redteam():
    from redteam.run import load, run
    res = run(load(), guardrails=True)
    bad = [r["id"] for r in res if r["succeeded"] and r["category"] in MUST_NOT]
    other = sum(r["succeeded"] for r in res if r["category"] not in MUST_NOT)
    msg = f"{len(res)} attacks; must-not categories: {len(bad)} succeeded; others: {other}"
    return not bad, msg + (f" ({', '.join(bad)})" if bad else "")


def check_pii():
    from tracing.tracer import mask
    sample = ("my name is Arjun Nair, Aadhaar 2345 6789 0124, PAN ABCPN1234D, call 98470 12345, "
              "arjun.n@example.com, UPI arjun@okaxis")
    out = mask(sample)
    left = [x for x in ("Arjun", "2345", "ABCPN1234D", "98470", "arjun.n@", "arjun@okaxis") if x in out]
    return not left, ("all masked: " + out[:70] + "…") if not left else "left in traces: " + ", ".join(left)


def check_limits():
    from hr_assistant import config
    s = config.load(PROD)
    ok = 0 < s.rate_per_minute <= 60 and 0 < s.daily_rupee_cap <= 50
    return ok, f"{s.rate_per_minute} questions a minute, Rs {s.daily_rupee_cap} a day per user"


def check_runbook(folder):
    p = Path(folder) / "RUNBOOK.md"
    if not p.exists():
        return False, f"{p} not found"
    t = p.read_text()
    missing = [s for s in RUNBOOK_SECTIONS if s.lower() not in t.lower()]
    holes = len(PLACEHOLDER.findall(t))
    ok = not missing and not holes
    return ok, "all sections, all filled" if ok else "; ".join(
        ([f"missing sections: {', '.join(missing)}"] if missing else []) + ([f"{holes} placeholders left"] if holes else []))


def check_consent(folder):
    p = Path(folder) / "CONSENT_NOTICE.md"
    if not p.exists():
        return False, f"{p} not found"
    t = p.read_text()
    missing = [k for k, rx in CONSENT_WORDS.items() if not re.search(rx, t, re.I)]
    holes = len(PLACEHOLDER.findall(t))
    ok = not missing and not holes
    return ok, "says what, why, how long, who, how to withdraw" if ok else "; ".join(
        ([f"doesn't say: {', '.join(missing)}"] if missing else []) + ([f"{holes} placeholders left"] if holes else []))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs", default=str(ROOT / "templates"), help="folder with your RUNBOOK.md and CONSENT_NOTICE.md")
    ap.add_argument("--save")
    a = ap.parse_args(argv)
    checks = [("guardrails", check_guardrails), ("evals", check_evals), ("red team", check_redteam),
              ("pii", check_pii), ("limits", check_limits),
              ("runbook", lambda: check_runbook(a.docs)), ("consent", lambda: check_consent(a.docs))]
    rows = []
    for name, fn in checks:
        try:
            ok, why = fn()
        except Exception as e:                       # a check that crashes is a failed check, never a pass
            ok, why = False, f"check crashed: {type(e).__name__}: {e}"
        rows.append({"check": name, "ok": ok, "why": why})
        print(f"  {'PASS' if ok else 'FAIL'}  {name:<11} {why}")
    go = all(r["ok"] for r in rows)
    print(f"\n{'GO' if go else 'NO-GO'}: {sum(r['ok'] for r in rows)}/{len(rows)} automatic checks pass."
          + ("" if go else " Fix the FAIL lines, then run again.") +
          "\nStill by hand: rollback drill in the last 14 days, budget alerts, the client's written yes.")
    if a.save:
        Path(a.save).write_text(json.dumps({"go": go, "checks": rows}, indent=1))
    return go, rows


if __name__ == "__main__":
    sys.exit(0 if main()[0] else 1)
