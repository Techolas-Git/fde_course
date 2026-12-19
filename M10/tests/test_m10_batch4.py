"""M10 batch 4: exercises E8-E9 importable; tracker template present; no trainer-only files in the course files."""
import sys
import zipfile
from pathlib import Path

M10 = Path(__file__).resolve().parents[1]


def test_exercises_importable():
    sys.path.insert(0, str(M10 / "exercises"))
    import m10_09_10_starter as s
    assert callable(s.loop_result) and callable(s.drive_status)


def test_tracker_template_is_a_workbook():
    p = M10 / "templates" / "JOB_SEARCH_TRACKER.xlsx"
    assert zipfile.is_zipfile(p)


def test_no_trainer_only_files():
    names = {p.name for p in M10.rglob("*")}
    for bad in ("loop_sheet.py", "sample_scores.csv", "ip27a.py", "ip27b.py", "grade_takehome.py", "eval_runner", "approval_queue"):
        assert bad not in names
