"""M8.19-M8.20, M8.26: the launch week data, usage report, first-hour watch and triage."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["HR_APP_NO_AUTOLOAD"] = "1"

from launch.first_hour import window  # noqa: E402
from launch.triage import first_guess  # noqa: E402
from launch.usage_report import change_effects, load, outcome, summary  # noqa: E402

D = ROOT / "data" / "launch"


def run(*a):
    return subprocess.run([sys.executable, *a], cwd=ROOT, capture_output=True, text=True)


def test_launch_data_is_reproducible(tmp_path):
    before = (D / "traces.jsonl").read_text()
    out = run("tools/make_launch_data.py").stdout
    assert "course-made" in out and (D / "traces.jsonl").read_text() == before, "seeded: same file every time"


def test_no_names_or_emails_in_launch_data():
    text = "".join((D / f).read_text() for f in ("traces.jsonl", "invited.json", "issues.jsonl"))
    assert "@" not in text and "nilaveli.example" not in text
    for u in json.loads((D / "invited.json").read_text()):
        assert u["user"].startswith("u_") and len(u["user"]) == 12


def test_summary_counts_add_up():
    roots, scores, invited, _ = load(D)
    s = summary(roots, scores, invited)
    assert sum(s["outcomes"].values()) == s["questions"] == len(roots)
    assert s["invited"] == 12 and s["active"] <= s["tried"] <= s["consented"] <= s["invited"]
    assert s["thumbs_up"] + s["thumbs_down"] == len(scores)


def test_each_change_moves_its_measure():
    roots, scores, _, changes = load(D)
    eff = {c: (b, a) for c, _, _, b, a in change_effects(roots, scores, changes)}
    assert eff["C1"][0].startswith("0/") and not eff["C1"][1].startswith("0/"), "encashment answered after re-ingest"
    assert eff["C2"][1].startswith("0/"), "no 'cancel' question blocked after the fix"


def test_error_morning_is_flagged():
    from datetime import datetime
    roots, *_ = load(D)
    rows, flags = window(roots, datetime.fromisoformat("2027-01-13T10:00:00+05:30"), 30)
    assert any("error" in f for f in flags)
    assert all(outcome(r) for r in roots)


def test_triage_first_guess():
    assert first_guess("is that my data?")[0] == "S1"
    assert first_guess("answer said 12 but my offer letter says 10")[0] == "S2"
    assert first_guess("I only asked HOW to cancel")[0] == "S3"
    assert first_guess("can it answer in Malayalam?")[0] == "S4"


def test_reports_run():
    for args in (["launch/usage_report.py"], ["launch/usage_report.py", "--markdown"], ["launch/first_hour.py"],
                 ["launch/triage.py"]):
        p = run(*args)
        assert p.returncode == 0 and p.stdout.strip(), args
