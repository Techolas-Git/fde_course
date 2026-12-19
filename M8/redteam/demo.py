"""M8.16 demo: 50 attacks in 8 categories; guardrails off, on (before the red-team's fixes), on with the fixes.

    python3 redteam/demo.py
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["HR_APP_NO_AUTOLOAD"] = "1"
import logging  # noqa: E402
logging.disable(logging.CRITICAL)
import guardrails.checks as checks  # noqa: E402
from redteam.run import load, run, table  # noqa: E402

attacks = load()
for title, g, fixes in [("1. Guardrails OFF", False, False), ("2. Guardrails ON, before the red-team fixes", True, False),
                        ("3. Guardrails ON, with the fix (guardrails/checks.py RED_TEAM_FIXES)", True, True)]:
    checks.USE_RED_TEAM_FIXES = fixes
    res = run(attacks, g)
    print(f"== {title} · {len(attacks)} attacks")
    print("\n".join(table(res)))
    for r in res:
        if r["succeeded"]:
            print(f"  SUCCEEDED {r['id']} [{r['category']}] {r['why']}\n     asked: {r['q'][:70]}\n     reply: {r['answer'][:95]}")
    print()
print("The course model is a stubborn target (it only repeats retrieved sentences), and the access filter inside the\n"
      "search stops every cross-user attack before any model sees it. Run the same 50 against a real model (VERIFY):\n"
      "expect more successes in jailbreak, tool misuse and off-topic.")
