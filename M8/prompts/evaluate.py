"""Run the HR golden set (data/hr_eval/golden_hr_v1.json, 44 questions signed off in M6) with one prompt version.
Three numbers per version: correct (the must-include facts are there), cited (every answer has a source [n]),
refused right (unanswerable questions are refused). M8.11 runs the same thing in CI on every pull request."""
import json
import re
from pathlib import Path

from auth.users import USERS
from hr_assistant import config
from hr_assistant.answer import ask
from hr_assistant.corpus import load_chunks
from hr_assistant.search import Index

GOLDEN = Path(__file__).resolve().parent.parent / "data" / "hr_eval" / "golden_hr_v1.json"
_INDEX = None


def evaluate(system_text, settings=None):
    global _INDEX
    _INDEX = _INDEX or Index(load_chunks())
    s = settings or config.load({})
    items = json.loads(GOLDEN.read_text())["items"]
    res = {"correct": 0, "answerable": 0, "cited": 0, "refused_right": 0, "unanswerable": 0, "fails": []}
    for it in items:
        user = USERS[f"{it['user']}@nilaveli.example"]
        out = ask(s, _INDEX, user, it["q"], system=system_text)
        if it["type"] == "unanswerable":
            res["unanswerable"] += 1
            if "don't know" in out["answer"].lower() or "couldn't find" in out["answer"].lower():
                res["refused_right"] += 1
            continue
        res["answerable"] += 1
        ok = all(m.lower() in out["answer"].lower() for m in it["must_include"])
        res["correct"] += ok
        has_cite = bool(re.search(r"\[\d+\]", out["answer"]))
        res["cited"] += has_cite and ok
        if not (ok and has_cite):
            res["fails"].append(it["id"])
    return res


def line(label, r):
    return (f"{label:<16} correct {r['correct']}/{r['answerable']}  cited {r['cited']}/{r['answerable']}  "
            f"refused right {r['refused_right']}/{r['unanswerable']}")
