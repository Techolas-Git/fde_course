"""M6.09 demo: cited answers, checked.

    python3 agentic/citations_demo.py answers    # 3 questions: cited answer + source list
    python3 agentic/citations_demo.py check      # check every claim of 20 answers; and the 'bolt-on citation' mistake
    python3 agentic/citations_demo.py weak       # refuse on weak evidence; say so when versions disagree
"""
import json, sys
from agent_setup import build, CUR, questions
from ragkit.citations import cited_answer, check_claim, conflicts, format_answer, label


def answers():
    r, emb, rr = build()
    for q in ["How many casual leave days do I get in a year?",
              "How much do I get per km for my bike?",
              "What is Form 12B for?"]:
        hits = r.search(q, mode="hybrid", k=3, filters=CUR, rerank=rr)
        res = cited_answer(q, hits, emb)
        print(f"Q: {q}\n{format_answer(res)}\n")


# Answers "from general knowledge" with a citation added afterwards (written by hand for the demo: typical of a
# model that answers first and cites later). Each is cited to the top search result.
BOLT_ON = [
    ("How many casual leave days do I get in a year?", "Most companies give 8 casual leave days a year."),
    ("When do I need a doctor's note for being unwell?", "A medical certificate is needed after 3 days of sick leave."),
    ("How much do I get per km for my bike?", "Two-wheelers are paid Rs 4 per km."),
    ("How many days a week can I work from home?", "You can work from home 3 days a week."),
    ("How long is paternity leave?", "Paternity leave is 15 days."),
    ("What is the hotel limit per night in a metro city?", "The hotel limit is Rs 6,000 per night in a metro city."),
]


def check():
    r, emb, rr = build()
    ok = part = bad = 0
    for item in questions():
        hits = r.search(item["q"], mode="hybrid", k=3, filters=CUR, rerank=rr)
        res = cited_answer(item["q"], hits, emb, max_sentences=2)
        for cl in res["claims"]:
            v, _ = check_claim(cl["claim"], cl["chunk"]["text"])
            ok += v == "SUPPORTED"; part += v == "PARTLY"; bad += v == "NOT_SUPPORTED"
    n = ok + part + bad
    print(f"20 grounded answers, {n} claims, each checked against the chunk it cites")
    print(f"  SUPPORTED {ok}   PARTLY {part}   NOT_SUPPORTED {bad}\n")
    print("6 answers written first, then cited to the top search result ('citations bolted on at the end'):")
    for q, claim in BOLT_ON:
        top = r.search(q, mode="hybrid", k=1, filters=CUR, rerank=rr)[0]
        v, why = check_claim(claim, top["text"])
        print(f"  {v:13s} {claim}  ({why})")
    print("  (The 'after 3 days' claim is wrong, the policy says more than 2 days, but it passes: a '3' appears")
    print("   elsewhere in that section. A code check cannot tell which 3 a sentence means.)")
    print("\nA made-up claim, checked:")
    src = [c for c in r.chunks if c["doc"] == "leave_policy_v3.2.md" and c["section_no"] == 1][0]
    for claim in ["You get 12 days of casual leave a year.", "You get 14 days of casual leave a year.",
                  "Casual leave can be carried forward to next year."]:
        v, why = check_claim(claim, src["text"])
        print(f"  {v:13s} {claim}   ({why})")
    print(f"  (source: {label(src)})")
    print("  The third claim is FALSE (the table says carry forward: No) but the code check passes it: it only")
    print("  checks numbers and words. That is why reworded claims also get the LLM check (LLM_CHECK_PROMPT).")


def weak():
    r, emb, rr = build()
    q = "Is there a gym membership benefit?"
    hits = r.search(q, mode="hybrid", k=3, filters=CUR, rerank=rr)
    print(f"Q: {q}\n   best chunk: {hits[0]['doc']} s{hits[0]['section_no']}\n{format_answer(cited_answer(q, hits, emb))}\n")
    q = "How many casual leave days do I get in a year?"
    hits = r.search(q, mode="hybrid", k=4, rerank=rr)                   # no status filter on purpose
    res = cited_answer(q, hits, emb)
    print(f"Q: {q}   (no version filter)\n{format_answer(res, conflicts(hits))}")


if __name__ == "__main__":
    {"answers": answers, "check": check, "weak": weak}[sys.argv[1] if sys.argv[1:] else "answers"]()
