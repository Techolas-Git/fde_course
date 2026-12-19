# Tests for llm.py with the LLM mocked.   Run:  pytest -q test_llm.py
import json

import pytest

import llm
from fake_llm import FakeClient
from models import MealPlanRequest

MEAL = {"name": "Appam and stew", "uses": ["rice", "coconut"], "minutes": 30}
GOOD = json.dumps({"days": [{"day": 1, "breakfast": MEAL, "lunch": MEAL, "dinner": MEAL}],
                   "shopping_list": ["yeast"]})
REQ = MealPlanRequest(ingredients=["rice", "coconut"], days=1)


def test_good_reply_is_parsed():
    client = FakeClient([GOOD])
    plan = llm.get_plan(REQ, client)
    assert plan.days[0].breakfast.name == "Appam and stew"
    assert client.calls == 1


def test_bad_then_good_retries_once():
    client = FakeClient(["Sure! Here is your plan:", GOOD])
    plan = llm.get_plan(REQ, client)
    assert client.calls == 2
    assert plan.shopping_list == ["yeast"]


def test_two_bad_replies_raise_plan_error():
    client = FakeClient(['{"days": "three"}', "not json"])
    with pytest.raises(llm.PlanError):
        llm.get_plan(REQ, client)
    assert client.calls == 2
