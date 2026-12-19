"""M10 batch 2: take-home briefs and data; exercises E4-E5 are importable."""
import csv
import json
from pathlib import Path

M10 = Path(__file__).resolve().parents[1]
T = M10 / "takehome"


def test_brief_a_data():
    assert len(list((T / "brief_A" / "data" / "invoices").glob("*.txt"))) == 12
    sup = list(csv.DictReader(open(T / "brief_A" / "data" / "suppliers.csv")))
    assert len(sup) == 4 and "Pachakili" in (T / "brief_A" / "BRIEF.md").read_text()


def test_brief_b_data():
    assert len(list((T / "brief_B" / "data" / "enquiries").glob("*.txt"))) == 10
    homes = json.loads((T / "brief_B" / "data" / "homes.json").read_text())
    assert [h["capacity"] for h in homes] == [4, 8, 2]


def test_briefs_say_made_up_and_draft_only():
    for b in "AB":
        s = (T / f"brief_{b}" / "BRIEF.md").read_text().lower()
        assert "made up" in s and "synthetic" in s and "draft" in s


def test_starters_have_no_secrets_and_ignore_env():
    for b in "AB":
        st = T / f"brief_{b}" / "starter"
        assert not (st / ".env").exists() and ".env" in (st / ".gitignore").read_text()


def test_no_answers_in_the_course_files():
    assert not list(T.rglob("truth_*.json")) and not list(T.rglob("grade_takehome.py"))
