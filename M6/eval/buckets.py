"""Failure buckets (M6.12). A list of 40 failures is useless; "11 retrieval misses, 3 made-up claims" tells you
what to fix first. Checked in this order (the first match wins):

  should_have_refused  - unanswerable or not allowed, but it answered
  refused_wrongly      - it refused, but the answer was in the documents it may see
  retrieval_missed     - the right section never came back from the search
  wrong_chunk          - the right section came back, but the answer was built from another one
  made_up              - a claim no retrieved text supports
  wrong_citation       - the claim is true, but the citation points to the wrong source
  incomplete           - right source, right citation, but a fact the expert expects is missing
  too_slow             - correct, but over the latency budget
"""
from judge import is_source, answerable

ORDER = ["should_have_refused", "refused_wrongly", "retrieval_missed", "wrong_chunk", "made_up",
         "wrong_citation", "incomplete", "too_slow"]
FIX_HINT = {
    "should_have_refused": "raise the weak-evidence threshold; check permissions are filtered in the search",
    "refused_wrongly": "lower the weak-evidence threshold; add synonyms / rewriting so the question matches",
    "retrieval_missed": "better chunking, hybrid search, query rewriting, filters that are too strict",
    "wrong_chunk": "reranking; pass fewer, better chunks to the answer step",
    "made_up": "tighter answer prompt (only from sources); citation check before sending",
    "wrong_citation": "number citations per claim; run the citation check",
    "incomplete": "allow a second sentence; split multi-part questions",
    "too_slow": "fewer searches, cache, stream progress, shorter answers",
}


def bucket(item, rec, scores, latency_s, budget_s):
    """Returns the bucket name, or None if the question passed."""
    if not answerable(item):
        return None if rec["refused"] else "should_have_refused"
    if rec["refused"]:
        return "refused_wrongly" if scores.get("context_recall", 0) > 0 else "retrieval_missed"
    if scores.get("context_recall", 0) == 0:
        return "retrieval_missed"
    if scores.get("faithfulness", 1) < 1:
        return "made_up"
    if not scores.get("citation_ok"):
        return "wrong_citation" if scores.get("correctness", 0) == 1 else "wrong_chunk"
    if scores.get("correctness", 0) < 1:
        return "incomplete"
    if latency_s > budget_s:
        return "too_slow"
    return None


def classify(f):
    """For the 15-failure exercise: f has the yes/no facts a person writes down while reading a failure."""
    if not f["answerable"]:
        return "should_have_refused"
    if f["refused"]:
        return "refused_wrongly" if f["right_section_retrieved"] else "retrieval_missed"
    if not f["right_section_retrieved"]:
        return "retrieval_missed"
    if not f["claim_supported_by_any_retrieved"]:
        return "made_up"
    if not f["answer_built_from_right_section"]:
        return "wrong_chunk"
    if not f["citation_points_to_right_source"]:
        return "wrong_citation"
    if not f["all_expected_facts"]:
        return "incomplete"
    return "too_slow"
