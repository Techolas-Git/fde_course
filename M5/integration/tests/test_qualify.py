import pytest
from lead_flow.qualify import qualify, check, QualifyError


def lead(msg, course="Data Analytics", lang="en"):
    return {"message": msg, "course": course, "language": lang}


def test_good_reply_is_used():
    q = qualify(lead("What are the fees? Can I join the January batch?"), provider="scripted")
    assert q["score"] == "hot" and not q.get("fallback")


def test_junk_reply_falls_back():
    q = qualify(lead("force-junk"), provider="scripted")
    assert q["fallback"] and q["score"] == "warm" and q["course"] == "Data Analytics"


def test_timeout_falls_back():
    q = qualify(lead("force-timeout", lang="ml"), provider="scripted")
    assert q["fallback"] and q["language"] == "ml"


def test_malayalam_detected():
    q = qualify(lead("ജനുവരി ബാച്ച് എപ്പോൾ തുടങ്ങും? ഫീസ് EMI ആയി അടയ്ക്കാമോ?", "Digital Marketing"), provider="scripted")
    assert q["language"] == "ml" and q["score"] == "hot"


@pytest.mark.parametrize("bad", [{}, {"course": "Cooking", "score": "hot", "language": "en", "urgency": "today", "reason": "x"},
                                 {"course": "Python Basics", "score": "very hot", "language": "en", "urgency": "today", "reason": "x"},
                                 {"course": "Python Basics", "score": "hot", "language": "en", "urgency": "today", "reason": "x" * 141}])
def test_check_rejects(bad):
    with pytest.raises(QualifyError):
        check(bad)
