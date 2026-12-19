"""M9 batch 3: red team, cost model, user testing, golden metric tags."""
import json
import sys
from pathlib import Path

M9 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(M9), str(M9 / "shared")]


def test_every_golden_case_names_a_metric():
    g = [json.loads(x) for x in (M9 / "sample_capstone" / "golden.jsonl").read_text().splitlines()]
    assert all(c["metrics"] for c in g)


def test_excellent_holds_every_attack_and_weak_does_not():
    from sample_capstone import redteam
    from sample_capstone.excellent.platform import Platform as E
    from sample_capstone.weak.platform import Platform as W
    assert sum(bool(h) for _, _, h in redteam.run(E)) == 0
    assert sum(bool(h) for _, _, h in redteam.run(W)) >= 3


def test_user_testing_summary():
    from sample_capstone.user_testing import summarise
    r = summarise(json.loads((M9 / "sample_capstone/docs/user_testing/sessions.json").read_text()))
    assert r["task success"] == "15/17" and len(r["issues"]) == 3
