import pytest
from interview_prep.ip16 import (a1_count_by, a2_first_unique, a3_balanced, a4_merge_slots, a5_top_k,
                    B1LRU, b2_longest_unique, b3_max_in_window, b4_run_order, b5_rooms_needed)


def test_a1():
    rows = [{"course": "Data Analytics"}, {"course": "Python Basics"}, {"course": "Data Analytics"}]
    assert a1_count_by(rows, "course") == {"Data Analytics": 2, "Python Basics": 1}
    assert a1_count_by([], "course") == {}


def test_a2():
    assert a2_first_unique("kochikozhikode") == 2      # 'c'
    assert a2_first_unique("aabb") == -1
    assert a2_first_unique("") == -1


def test_a3():
    assert a3_balanced("{name} ({course}) [hot]")
    assert not a3_balanced("{name)")
    assert not a3_balanced("((")
    assert a3_balanced("")


def test_a4():
    assert a4_merge_slots([[540, 600], [570, 630], [700, 720], [720, 750]]) == [[540, 630], [700, 750]]
    assert a4_merge_slots([]) == []


def test_a5():
    w = ["fees", "batch", "fees", "emi", "batch", "fees", "online"]
    assert a5_top_k(w, 2) == ["fees", "batch"]
    assert a5_top_k(["b", "a"], 1) == ["a"]


def test_b1():
    c = B1LRU(2)
    c.put("a", 1); c.put("b", 2); c.get("a"); c.put("c", 3)
    assert c.get("b") == -1 and c.get("a") == 1 and c.get("c") == 3


def test_b2():
    assert b2_longest_unique("abcabcbb") == 3
    assert b2_longest_unique("malappuram") == 5    # "puram"
    assert b2_longest_unique("") == 0


def test_b3():
    assert b3_max_in_window([0, 1, 2, 9, 10, 11, 12], 10) == 4
    assert b3_max_in_window([0, 10, 20], 10) == 1


def test_b4():
    nodes = ["Webhook", "Verify", "Claim", "CRM", "Slack"]
    edges = [("Webhook", "Verify"), ("Verify", "Claim"), ("Claim", "CRM"), ("Claim", "Slack")]
    assert b4_run_order(nodes, edges) == ["Webhook", "Verify", "Claim", "CRM", "Slack"]
    with pytest.raises(ValueError):
        b4_run_order(["A", "B"], [("A", "B"), ("B", "A")])


def test_b5():
    assert b5_rooms_needed([[540, 560], [545, 600], [560, 580], [600, 620]]) == 2
    assert b5_rooms_needed([]) == 0
