"""Tests for the M6.11-M6.15 tools: judge, buckets, runner, coverage, doc check, impact estimate, scoreboard."""
import json, os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "eval"), os.path.join(ROOT, "city_guide")]
os.chdir(ROOT)

from judge import has_fact, NaiveJudge
from buckets import classify, bucket
from runner import modelled_latency, rupees, summarise


def test_has_fact_whole_numbers():
    assert has_fact("You get 12 days [1].", "12")
    assert not has_fact("You get 120 days.", "12")
    assert has_fact("Rs 11.0 - 18.0 lakh", "11.0 - 18.0")


def test_classify_order():
    base = dict(answerable=True, refused=False, right_section_retrieved=True, claim_supported_by_any_retrieved=True,
                answer_built_from_right_section=True, citation_points_to_right_source=True, all_expected_facts=True)
    assert classify({**base, "answerable": False}) == "should_have_refused"
    assert classify({**base, "refused": True}) == "refused_wrongly"
    assert classify({**base, "refused": True, "right_section_retrieved": False}) == "retrieval_missed"
    assert classify({**base, "claim_supported_by_any_retrieved": False}) == "made_up"
    assert classify({**base, "citation_points_to_right_source": False}) == "wrong_citation"
    assert classify({**base, "all_expected_facts": False}) == "incomplete"


def test_bucket_refusals():
    item = {"sources": [], "must_include": []}
    assert bucket(item, {"refused": True}, {}, 1.0, 5) is None
    assert bucket(item, {"refused": False}, {}, 1.0, 5) == "should_have_refused"


def test_latency_and_cost_model():
    assert modelled_latency({"searches": 1, "llm_calls": 2, "tokens_out": 60}) == 2.4
    assert round(rupees(1_000_000, 0), 2) == 9.3          # US$0.10 per 1M input tokens at Rs 93


def test_naive_judge_likes_length():
    short = NaiveJudge().verdict("How long is paternity leave?", "10 working days [1].")
    long = NaiveJudge().verdict("How long is paternity leave?", "Paternity leave is definitely an important benefit "
                                "and employees always get a generous amount of paid time when a child is born. " * 2)
    assert long[1] > short[1]


def test_golden_sets_are_well_formed():
    for p in ["data/hr_eval/golden_hr_v1.json", "data/travel_eval/golden_kochi_v1.json"]:
        g = json.load(open(p))
        assert 40 <= len(g["items"]) <= 60
        ids = [x["id"] for x in g["items"]]
        assert len(ids) == len(set(ids))
        assert any(x["type"] == "unanswerable" for x in g["items"])


def test_coverage_flags_the_draft():
    from coverage import check
    problems = check("data/travel_eval/golden_kochi_draft.json")
    assert any("unanswerable" in p for p in problems) and any("signed off" in p for p in problems)
    assert check("data/travel_eval/golden_kochi_v1.json") == []


def test_doc_check_strong_vs_weak():
    from doc_check import check
    assert check("design", "data/deliverables/design_doc_strong.md") == 10
    assert check("design", "data/deliverables/design_doc_weak.md") <= 2
    assert check("handover", "data/deliverables/handover_doc_strong.md") == 10
    assert check("handover", "data/deliverables/handover_doc_weak.md") <= 2


def test_full_plan_breaks_the_latency_promise():
    from impact_estimate import OPTIONS
    s, c, tin, tout, *_ = OPTIONS["A full plan"]
    assert modelled_latency({"searches": s, "llm_calls": c, "tokens_out": tout}) > 5
    s, c, tin, tout, *_ = OPTIONS["B smaller plan"]
    assert modelled_latency({"searches": s, "llm_calls": c, "tokens_out": tout}) <= 5


def test_summary_marks_untested_refusals():
    rows = [{"type": "easy", "scores": {"correctness": 1, "citation_ok": 1, "faithfulness": 1, "answer_relevancy": 1,
                                        "context_recall": 1, "context_precision": 1},
             "refused": False, "latency_s": 2.0, "rs": 0.01, "passed": True, "bucket": None}]
    items = [{"sources": [{"doc": "a", "section": 1}]}]
    th = {"correct_with_citation": 0.8, "refused_when_should": 1.0, "faithfulness": 0.95, "p90_latency_s": 5,
          "rs_per_question": 0.05}
    s = summarise(rows, items, th)
    assert s["refused_when_should"] is None and s["checks"]["refused_when_should"]


def test_hr_pipeline_eval_is_stable():
    from systems import HRPipeline
    from judge import CourseJudge
    from runner import evaluate
    sysm = HRPipeline()
    run = evaluate(sysm, json.load(open("data/hr_eval/golden_hr_v1.json")),
                   json.load(open("data/hr_eval/thresholds_hr.json")), CourseJudge(sysm.emb))
    assert run["summary"]["passed"] == 31 and run["summary"]["faithfulness"] == 1.0
    assert next(r for r in run["rows"] if r["id"] == "HR38")["refused"]        # Anu may not see salary bands


def test_baseline_guide_runs():
    from my_guide import MyGuide
    rec = MyGuide().answer({"q": "When is Mattancherry Palace open?"})
    assert rec["claims"] and rec["retrieved"] and not rec["refused"]
