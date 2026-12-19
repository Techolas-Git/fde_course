"""Backend tests with the LLM mocked: no API key, no cost, same answer every time."""
import json

import pytest

from planner.models import Profile
from planner.service import FRIENDLY_ERROR, PlannerError, make_plan

ANU = Profile(name="Anu", education="BCom, 2025", skills=["Excel", "Tally"], interests=["data"], goal="Data analyst job in Kochi")
GOOD = json.dumps({
    "target_roles": ["Junior data analyst", "MIS executive"],
    "skill_gaps": ["SQL", "Power BI"],
    "roadmap": [{"days": "1-30", "focus": "SQL basics"}, {"days": "31-60", "focus": "Power BI"}, {"days": "61-90", "focus": "2 portfolio projects"}],
})


def test_valid_reply_becomes_a_plan():
    plan = make_plan(ANU, lambda system, user: GOOD)
    assert plan.target_roles[0] == "Junior data analyst"
    assert len(plan.roadmap) == 3


def test_retries_once_after_bad_json():
    replies = iter(["Sure! Here is your plan:", GOOD])
    plan = make_plan(ANU, lambda s, u: next(replies))
    assert plan.skill_gaps == ["SQL", "Power BI"]


def test_two_bad_replies_give_a_friendly_error():
    with pytest.raises(PlannerError) as err:
        make_plan(ANU, lambda s, u: '{"target_roles": []}')
    assert str(err.value) == FRIENDLY_ERROR


def test_prompt_never_asks_for_salary_promises():
    seen = {}
    make_plan(ANU, lambda s, u: seen.setdefault("system", s) and GOOD)
    assert "Do not promise jobs or salaries" in seen["system"]
