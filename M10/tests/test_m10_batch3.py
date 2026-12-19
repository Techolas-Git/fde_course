"""M10 batch 3: debugging practice repos fail on their planted bug; the STAR template; E6-E7 importable."""
import subprocess
import sys
from pathlib import Path

M10 = Path(__file__).resolve().parents[1]


def _fails(repo):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=M10 / "debugging" / repo,
                       capture_output=True, text=True)
    return r.returncode, r.stdout


def test_delivery_slots_shows_the_bug():
    code, out = _fails("delivery_slots")
    assert code == 1 and "3 failed" in out


def test_refund_rules_shows_the_bug():
    code, out = _fails("refund_rules")
    assert code == 1 and "3 failed" in out


def test_practice_readmes_have_a_complaint():
    for repo in ("delivery_slots", "refund_rules"):
        assert "## The complaint" in (M10 / "debugging" / repo / "README.md").read_text()


def test_no_exit_loop_repos_or_answers_in_course_files():
    names = {p.name for p in M10.rglob("*")}
    assert not {"eval_runner", "approval_queue"} & names
    assert not [p for p in M10.rglob("*ANSWERS*")]


def test_star_template_and_exercises():
    assert "never invent" in (M10 / "templates" / "STAR_STORIES.md").read_text().lower()
    sys.path.insert(0, str(M10 / "exercises"))
    import m10_06_08_starter as s
    assert callable(s.star_check) and callable(s.first_bad)
