"""M10 batch 1: resume, GitHub profile and case-study checks; the portfolio build."""
import json
import sys
from pathlib import Path

M10 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(M10))
from resume.resume_check import check, bullet_problems, personal_data  # noqa: E402
from github.profile_check import profile_problems  # noqa: E402
from portfolio.case_check import problems as case_problems, missing_parts  # noqa: E402
from portfolio.build import build  # noqa: E402

S = M10 / "resume" / "samples"


def test_good_resumes_pass_and_weak_ones_dont():
    assert check((S / "fresher_good.md").read_text()) == []
    assert check((S / "professional_good.md").read_text()) == []
    assert len(check((S / "fresher_weak.md").read_text())) >= 10
    assert len(check((S / "professional_weak.md").read_text())) >= 6


def test_bullets_and_personal_data():
    assert bullet_problems("Cut failed jobs from 40 to 6 a month") == []
    assert len(bullet_problems("Responsible for the backend")) == 2
    assert personal_data("Date of birth: 1 Jan 2004") == ["date of birth"]
    assert personal_data("+91 90000 00001") == []


def test_github_profiles():
    g = M10 / "github" / "samples"
    assert profile_problems(json.loads((g / "profile_good.json").read_text())) == []
    weak = profile_problems(json.loads((g / "profile_weak.json").read_text()))
    assert any(".env" in p for p in weak) and any("course-made" in p for p in weak)


def test_case_studies():
    for f in (M10 / "portfolio" / "cases").glob("*.md"):
        assert case_problems(f.read_text()) == [], f.name
    weak = (M10 / "portfolio" / "samples" / "capstone_weak.md").read_text()
    assert len(missing_parts(weak)) == 6


def test_build(tmp_path):
    n = build("Test", "Line", [("GitHub", "https://example.com")], M10 / "portfolio" / "cases", tmp_path)
    assert n == 3 and (tmp_path / "index.html").exists()
    assert "course-made" in (tmp_path / "index.html").read_text()
