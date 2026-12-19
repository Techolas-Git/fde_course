"""Exercises M6.11-M6.15 (code parts). The writing parts are in each unit's Exercises sheet.

  python3 exercises/m6_11_15_starter.py D2     # measurement table -> 2 sentences of "why"
  python3 exercises/m6_11_15_starter.py D3     # your monthly cost
  python3 exercises/m6_11_15_starter.py E1     # every metric for one question
  python3 exercises/m6_11_15_starter.py E3     # sort 15 failures into buckets
  python3 exercises/m6_11_15_starter.py G1     # coverage of the draft golden set
  python3 exercises/m6_11_15_starter.py G3     # thresholds from a success metric
  python3 exercises/m6_11_15_starter.py C1     # impact numbers for a change
Fill in every TODO. Answers are checked by the trainer (the solutions are not in this zip).
"""
import json, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
os.chdir(ROOT)
sys.path[:0] = [ROOT, os.path.join(ROOT, "eval"), os.path.join(ROOT, "city_guide")]

# ---------- M6.11 ----------
ROWS = [  # (chunks, search, rerank, found of 20, extra ms) - from city_guide/measure_choices.py
    ("fixed", "vector", "no", 16, 0), ("fixed", "hybrid", "no", 18, 0), ("fixed", "hybrid", "yes", 13, 18),
    ("structure", "vector", "no", 18, 0), ("structure", "hybrid", "no", 18, 0), ("structure", "hybrid", "yes", 19, 21)]


def D2_why(rows):
    """Return 2 sentences a founder understands: what you chose, the number that justifies it, and the cost of it.
    No jargon (no 'MRR', no 'RRF'). Use the rows, don't type the numbers in by hand."""
    # TODO
    return "TODO"


def D3_cost():
    from cost_month import monthly
    # TODO: put YOUR city's numbers in (questions per day, hosting) and print the total with the assumptions
    m = monthly(300)
    print(f"total Rs {m['total']:,.0f} a month (TODO: say what you assumed)")


# ---------- M6.12 ----------
def E1_metrics(qid="HR21"):
    """Print every metric for one golden question, then write ONE plain sentence per metric (in comments below)."""
    from systems import HRPipeline
    from judge import CourseJudge
    g = {x["id"]: x for x in json.load(open("data/hr_eval/golden_hr_v1.json"))["items"]}[qid]
    s = HRPipeline()
    rec = s.answer(g)
    print(f"{qid}: {g['q']}\n  answer: {rec['answer'][:120]}")
    for k, v in CourseJudge(s.emb).score(g, rec).items():
        print(f"  {k:18} {v:.2f}")
    # TODO: one sentence per metric: what does THIS number say about THIS answer?


def E3_bucket(f):
    """f is one raw failure from data/hr_eval/failures_15.json (question, needed, retrieved, answer, cited, latency).
    Return one of: should_have_refused, refused_wrongly, retrieval_missed, wrong_chunk, made_up, wrong_citation,
    incomplete, too_slow. Read eval/buckets.py for the order. (Hint: compare 'needed', 'retrieved' and 'cited'.)"""
    # TODO
    return "TODO"


# ---------- M6.13 ----------
def G1_coverage():
    from coverage import check
    problems = check("data/travel_eval/golden_kochi_draft.json")
    # TODO: write 5 new questions (one per missing type) in the same format, with expected answer and source
    new = []
    print(f"\nYou added {len(new)} questions.")


def G3_thresholds(metric_sentence):
    """Turn the success metric agreed with the client into pass thresholds the eval runner can check.
    Return a dict with keys correct_with_citation, refused_when_should, p90_latency_s, rs_per_question."""
    # TODO: read the numbers out of the sentence (don't invent targets the client didn't agree)
    return {}


# ---------- M6.15 ----------
def C1_impact():
    from impact_estimate import table
    # TODO: change the assumptions to your guide's (questions a day, share of plan requests) and copy the table into
    # your change impact note. Then write which option you recommend and why, in 2 lines.
    table(300, 0.2)


if __name__ == "__main__":
    ex = sys.argv[1] if len(sys.argv) > 1 else "D2"
    if ex == "D2":
        print(D2_why(ROWS))
    elif ex == "D3":
        D3_cost()
    elif ex == "E1":
        E1_metrics()
    elif ex == "E3":
        fs = json.load(open("data/hr_eval/failures_15.json"))
        for f in fs:
            print(f"{f['id']} {E3_bucket(f):20} {f['q']}")
    elif ex == "G1":
        G1_coverage()
    elif ex == "G3":
        print(G3_thresholds("8 in 10 real traveller questions answered correctly with a source; every unanswerable "
                            "question refused; answers within 5 seconds on a phone; under 5 paise a question"))
    elif ex == "C1":
        C1_impact()
