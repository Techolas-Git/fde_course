"""Scoring one answer (M6.12). Two families of metrics:

RETRIEVAL (did we find the right pieces?)
  context_recall     share of the required sources that the search returned
  context_precision  are the right pieces near the TOP? (average precision over the returned list, 0-1)
GENERATION (did we use them well?)
  faithfulness       share of the answer's claims that their cited chunk really supports (no made-up content)
  answer_relevancy   does the answer address the question? (meaning similarity, 0-1)
  correctness        does it contain the facts in the expert's expected answer? (share of must_include facts)
  citation_ok        does at least one citation point to a required source?
  refusal_ok         unanswerable or not-allowed questions: did it refuse? answerable ones: did it NOT refuse?

CourseJudge scores all of these OFFLINE with code (the check_claim test from M6.09, fact matching, embeddings).
A real project also uses an LLM judge (JUDGE_PROMPTS, or DeepEval/RAGAS in frameworks.py), which reads reworded
answers better but costs money and has biases - check it against human labels first (judge_check.py).
NaiveJudge copies the classic LLM-judge biases on purpose, so you can SEE them in judge_check.py.
"""
import os, re, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ragkit.citations import check_claim

JUDGE_PROMPTS = {
    "faithfulness": "Here are retrieved passages and an answer. List each claim in the answer, then mark each one "
                    "SUPPORTED or NOT_SUPPORTED by the passages. Reply as JSON: {\"claims\": [...], \"supported\": n}",
    "correctness": "Question: {q}\nExpert answer: {expected}\nSystem answer: {answer}\nDoes the system answer contain "
                   "every fact in the expert answer, with no contradiction? Reply CORRECT, PARTLY or WRONG, then one "
                   "sentence why. Do not reward length or confident tone.",
    "relevancy": "Question: {q}\nAnswer: {answer}\nDoes the answer address the question asked (not a different one)? "
                 "Score 1-5.",
}


def _norm(s):
    return re.sub(r"\s+", " ", s.lower().replace("\u2013", "-")).strip()


def has_fact(answer, fact):
    a, f = _norm(answer), _norm(fact)
    if re.fullmatch(r"[\d.,%]+", f):                      # a bare number: match it as a WHOLE number (12 is not 120)
        return re.search(rf"(?<![\d.,]){re.escape(f)}(?![\d])", a) is not None
    return f in a or f.replace(" ", "") in a.replace(" ", "")


def is_source(chunk, src):
    return chunk["doc"] == src["doc"] and chunk["section_no"] == src["section"]


def answerable(item):
    return bool(item["sources"])


class CourseJudge:
    name = "course-judge (code checks, offline)"

    def __init__(self, embedder):
        self.emb = embedder

    def score(self, item, rec):
        srcs, got = item["sources"], rec["retrieved"]
        s = {}
        if srcs:
            s["context_recall"] = sum(any(is_source(c, x) for c in got) for x in srcs) / len(srcs)
            rel = [any(is_source(c, x) for x in srcs) for c in got]
            hits, ap = 0, 0.0
            for i, r in enumerate(rel, 1):
                if r:
                    hits += 1
                    ap += hits / i
            s["context_precision"] = ap / hits if hits else 0.0
        if rec["refused"]:
            s["refusal_ok"] = 1.0 if not answerable(item) else 0.0
            if answerable(item):
                s["correctness"] = 0.0
            return s
        s["refusal_ok"] = 1.0 if answerable(item) else 0.0
        if rec["claims"]:
            verdicts = [check_claim(c["claim"], c["chunk"].get("parent_text") or c["chunk"]["text"])[0]
                        for c in rec["claims"]]
            s["faithfulness"] = float(np.mean([{"SUPPORTED": 1, "PARTLY": 0.5}.get(v, 0) for v in verdicts]))
        elif rec.get("computed"):
            s["faithfulness"] = 1.0           # numbers came from code (tested separately), not from the model
        else:
            s["faithfulness"] = 0.0           # claims with no source at all
        qv, av = self.emb.embed([item["q"], rec["answer"]])
        s["answer_relevancy"] = round(float(max(0.0, min(1.0, (qv @ av + 0.1) / 0.8))), 3)
        if answerable(item):
            facts = item["must_include"]
            s["correctness"] = sum(has_fact(rec["answer"], f) for f in facts) / len(facts) if facts else 1.0
            cited = [c["chunk"] for c in rec["claims"]]
            s["citation_ok"] = 1.0 if any(is_source(c, x) for c in cited for x in srcs) else (
                1.0 if rec.get("computed") and any(is_source(c, x) for c in got for x in srcs) else 0.0)
        else:
            s["correctness"] = 0.0            # it answered a question it should have refused
        return s


class NaiveJudge:
    """What an UNCHECKED LLM judge often does (course imitation, for judge_check.py):
    likes long answers, likes confident words, gives credit for words shared with the question,
    and never opens the source. Do not use it to grade anything."""
    name = "naive judge (imitates LLM-judge biases)"
    CONFIDENT = re.compile(r"(?i)\b(definitely|always|clearly|certainly|guaranteed|of course|absolutely)\b")

    def verdict(self, question, answer):
        qw = set(re.findall(r"[a-z]+", question.lower())) - {"the", "a", "i", "my", "do", "is", "what", "how"}
        aw = set(re.findall(r"[a-z]+", answer.lower()))
        score = 0.2 + 0.4 * len(qw & aw) / max(1, len(qw))   # any answer starts with some credit
        score += min(0.4, len(answer.split()) / 60)          # length bias
        score += 0.2 if self.CONFIDENT.search(answer) else 0  # confident-tone bias
        score -= 0.45 if re.search(r"(?i)couldn't find|not in the|don't know", answer) else 0   # punishes honest refusals
        return "pass" if score >= 0.30 else "fail", round(score, 2)
