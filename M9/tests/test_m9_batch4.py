"""M9 batch 4: presentation evidence, handover check, capstone scoring."""
import json
import sys
from pathlib import Path

M9 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(M9), str(M9 / "shared")]


def test_summary_checks():
    from sample_capstone.readout import check_summary
    d = M9 / "sample_capstone" / "docs"
    assert check_summary((d / "excellent/READOUT_SUMMARY.md").read_text()) == []
    assert len(check_summary((d / "weak/READOUT_SUMMARY.md").read_text())) >= 6


def test_handover_check():
    from sample_capstone.handover_check import problems
    d = M9 / "sample_capstone" / "docs"
    assert problems((d / "excellent/HANDOVER.md").read_text()) == []
    p = problems((d / "weak/HANDOVER.md").read_text())
    assert any("secret" in x for x in p) and len(p) >= 7


def test_unticked_access_is_flagged():
    from sample_capstone.handover_check import problems
    md = (M9 / "templates/HANDOVER_CAPSTONE.md").read_text()
    assert sum("access not transferred" in x for x in problems(md)) == 5


def test_scores_match_the_rubric_sheet():
    from sample_capstone.feedback import capstone, form_score, band, RUBRIC
    f = json.loads((M9 / "sample_capstone/docs/feedback/forms.json").read_text())
    totals = {v: capstone(RUBRIC[v], form_score(f[v]["scores"]))[0] for v in RUBRIC}
    assert totals == {"excellent": 89, "average": 52, "weak": 22}
    assert band(89) == "distinction" and band(52) == "resubmission"
