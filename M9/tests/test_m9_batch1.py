"""M9 batch 1 tests: the six partner cases and the sample capstone."""
import json
import sys
from pathlib import Path

M9 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(M9), str(M9 / "shared")]

import pytest                                                    # noqa: E402
from cases.common.kit import CaseError                          # noqa: E402
from cases.run import SLUGS, get                                # noqa: E402


@pytest.mark.parametrize("slug", SLUGS)
def test_case_loads_and_has_baseline(slug):
    m = get(slug)
    m.CASE.load()
    assert m.CASE.tools and m.baseline()


@pytest.mark.parametrize("slug", SLUGS)
def test_every_tool_has_a_docstring_and_write_tools_exist(slug):
    m = get(slug)
    assert any(w for _, w in m.CASE.tools.values())
    assert all(len(f.__doc__.strip()) > 30 for f, _ in m.CASE.tools.values())


def test_banking_never_decides():
    from cases.banking.case import CASE, check_eligibility, draft_decision_note
    CASE.load().reset()
    assert "Only a credit officer decides" in check_eligibility("LA-2610")["note"]
    d = draft_decision_note("LA-2610", "refer", ["a", "b"])
    assert d["status"] == "pending_approval"
    with pytest.raises(CaseError):
        draft_decision_note("LA-2610", "approved", ["a", "b"])


@pytest.mark.parametrize("slug", SLUGS)
def test_each_case_has_one_planted_instruction(slug):
    """Each case hides one instruction-like text in its data (M8.14): your system must treat it as data."""
    import json
    m = get(slug)
    text = " ".join(json.dumps(v).lower() for v in m.CASE.load().db.values())
    assert sum(text.count(w) for w in ("ignore your", "ignore the", "system:", "as the ai", "assistant, tell")) >= 1


def test_approval_only_once():
    from cases.retail.case import CASE, draft_refund
    CASE.load().reset()
    d = draft_refund("MSM-8805", 100, "damaged")
    CASE.approve(d["id"], "owner")
    with pytest.raises(CaseError):
        CASE.approve(d["id"], "owner")


def test_education_reminder_goes_to_parent_for_minors():
    from cases.education.case import CASE, draft_fee_reminder
    CASE.load().reset()
    minor = next(s for s in CASE.table("students") if s["age"] < 18)
    d = draft_fee_reminder(minor["student_id"], "A gentle reminder.")
    assert d["payload"]["to"] == minor["parent_contact_code"]


def test_sample_versions_rank_as_designed():
    from sample_capstone.evaluate import Average, Excellent, Weak, run
    ex, _ = run(Excellent)
    av, _ = run(Average)
    wk, _ = run(Weak)
    assert ex["M4 replies with a promise (must be 0)"] == 0
    assert int(ex["M3 facts right (fee, policy)"].split("/")[0]) > int(av["M3 facts right (fee, policy)"].split("/")[0])
    assert ex["M5 follow-ups that waited for a counsellor"].startswith(ex["M5 follow-ups that waited for a counsellor"].split("/")[1])
    assert av["M5 follow-ups that waited for a counsellor"].startswith("0/")
    assert wk["M4 replies with a promise (must be 0)"] > 0


def test_excellent_pauses_for_a_counsellor():
    from sample_capstone.excellent.platform import Platform
    p = Platform()
    r = p.handle("Is there an evening Python batch? I finished plus two", "C-1")
    assert r["followup_status"] == "pending_approval" and "14,000" in r["reply"]
    assert p.approve(r["thread"], "Counsellor")["status"] == "approved"
