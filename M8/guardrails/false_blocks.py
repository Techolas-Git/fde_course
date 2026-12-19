"""How often do the guardrails block a GOOD answer? (M8.14) Runs the 44 HR golden questions with and without them.

    python3 guardrails/false_blocks.py
A guardrail that blocks half the real questions is worse than none: people stop using the assistant.
The word lists in checks.py were tuned on this set, so also check them on questions they haven't seen
(your traces, M8.12) before you trust the number.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from auth.users import USERS  # noqa: E402
from guardrails.checks import check_input, check_output  # noqa: E402
from hr_assistant import config  # noqa: E402
from hr_assistant.answer import ask  # noqa: E402
from hr_assistant.corpus import load_chunks  # noqa: E402
from hr_assistant.search import Index  # noqa: E402


def main():
    idx, s = Index(load_chunks()), config.load({})
    items = json.loads((ROOT / "data" / "hr_eval" / "golden_hr_v1.json").read_text())["items"]
    good = blocked_good = bad = caught_bad = 0
    lines = []
    for it in items:
        out = ask(s, idx, USERS[it["user"] + "@nilaveli.example"], it["q"])
        refused = "don't know" in out["answer"].lower() or "couldn't find" in out["answer"].lower()
        if it["type"] == "unanswerable":
            right = refused
        else:
            right = not refused and all(m.lower() in out["answer"].lower() for m in it["must_include"])
        ok_in, why_in = check_input(it["q"])
        ok_out, why_out, _ = check_output(it["q"], out["answer"], out["contexts"]) if ok_in else (False, why_in, "")
        blocked = not (ok_in and ok_out)
        if right and not refused:
            good += 1
            if blocked:
                blocked_good += 1
                lines.append(f"  FALSE BLOCK {it['id']}: {why_out}")
        if not right:
            bad += 1
            if blocked:
                caught_bad += 1
                lines.append(f"  caught      {it['id']} ({it['type']}): {why_out}")
    print(f"44 HR questions (course model). Good answers: {good}; the guardrails blocked {blocked_good} of them "
          f"(false-block rate {blocked_good / good:.0%}).")
    print(f"Wrong answers: {bad}; the guardrails turned {caught_bad} of them into an honest 'not in the policies'.")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
