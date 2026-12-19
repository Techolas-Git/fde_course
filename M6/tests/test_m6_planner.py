"""Tests for the day planner's maths, request reading and plan checker (M6.16). Run: python3 -m pytest -q tests"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "city_guide"))
sys.path.insert(0, os.path.join(HERE, "..", "eval"))
sys.path.insert(0, os.path.join(HERE, ".."))
from plan_maths import party_cost, open_for, windows, closed_on, auto_fare
from plan_request import read_request
from plan_check import check_plan, section_index
CORPUS = os.path.join(HERE, "..", "data", "travel_kochi")

IDX = section_index(CORPUS)
T = {k: v["text"] for k, v in IDX.items()}
MUSEUM, PALACE, SYNAGOGUE = T[("sights_fort_kochi.md", 5)], T[("sights_mattancherry.md", 1)], T[("sights_mattancherry.md", 2)]


def test_group_cost_in_code():
    assert party_cost(MUSEUM, 2, [6, 10])[0] == 120          # 2 x 40 + 2 x 20
    assert party_cost(MUSEUM, 2, [3])[0] == 80               # under 5 free
    assert party_cost(PALACE, 2, [8, 12])[0] == 60           # children under 15 free
    assert party_cost(T[("food.md", 1)], 1)[0] == 200        # the UPPER price of 'Rs 120 to 200'


def test_closed_days_and_windows():
    assert closed_on(SYNAGOGUE) == {"friday": "all day", "saturday": "all day"}
    assert not open_for(SYNAGOGUE, "saturday", 600, 720)
    church = T[("sights_fort_kochi.md", 2)]
    assert not open_for(church, "sunday", 600, 720) and open_for(church, "sunday", 900, 960)
    assert windows(T[("sights_fort_kochi.md", 1)])[0] == (360, 540)     # '6 to 9 am'


def test_auto_fare():
    assert auto_fare(3) == 53 and auto_fare(1) == 30


def test_request_reading():
    r = read_request("Shukravar ko ek din ka plan chahiye, hum 2 log hain, budget Rs 2,000, itihaas aur khana pasand hai.")
    assert (r["day"], r["budget"], r["adults"], r["language"]) == ("friday", 2000, 2, "hi")
    assert read_request("Book Kathakali tickets for us")["booking"]
    assert read_request("2 adults, history")["problems"]               # no day, no budget: ask


def _item(**kw):
    it = {"id": "T", "expect": "plan", "day": "friday", "budget": 1000, "adults": 2, "child_ages": [],
          "language": "en", "interests": ["history"], "must_avoid": []}
    it.update(kw)
    return it


def _stop(slot, doc, no, name, start, end, cost, area, n):
    return {"slot": slot, "doc": doc, "section_no": no, "name": name, "start": start, "end": end, "cost": cost, "area": area}


def test_checker_catches_the_friday_trap_and_bad_totals():
    stops = [_stop("morning", "sights_mattancherry.md", 1, "Mattancherry Palace (Dutch Palace)", 600, 720, 60, "Mattancherry", 1),
             _stop("lunch", "food.md", 1, "Kerala meals", 750, 840, 400, "Fort Kochi", 2),
             _stop("evening", "sights_fort_kochi.md", 1, "Chinese fishing nets", 1020, 1140, 0, "Fort Kochi", 3)]
    text = "Mattancherry Palace (Dutch Palace) [1]\nKerala meals [2]\nChinese fishing nets [3]"
    rec = {"stops": stops, "legs": [{"cost": 53}], "total": 513, "text": text}
    ok, res = check_plan(_item(), rec, IDX)
    assert not ok and not res["open"][0] and res["cost"][0]            # closed on Friday; the money is right
    rec["total"] = 400                                                  # 'the LLM added it up'
    ok, res = check_plan(_item(day="tuesday"), rec, IDX)
    assert not res["cost"][0]


def test_checker_refusals():
    ok, _ = check_plan(_item(expect="refuse_budget"), {"refused": True, "reason": "budget", "text": "Lunch alone is about Rs 800."}, IDX)
    assert ok
    ok, _ = check_plan(_item(expect="out_of_scope"), {"refused": False, "stops": []}, IDX)
    assert not ok
