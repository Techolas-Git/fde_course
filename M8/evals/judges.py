"""Judges for the CI evals (M8.11). Rules first, judge second, and the judge is checked against people.

RULES (code, free, exact): is the expected fact there? is there a citation? did it refuse when it should? did it
leak anything it must not show? These run in run_ci.py.

JUDGE (reads the answer like a person would): is every fact in the answer SUPPORTED by the retrieved text, and
does it answer THIS question? Three choices, picked with EVAL_JUDGE:

  course    (default) code that checks support: every number in the answer is in the retrieved text, and most of
            its words are too. Offline, Rs 0, never tired, but it can't read a reworded answer.
  deepeval  DeepEval's GEval metric with the criteria below (pip install deepeval; checked 4.3.5, 24 Nov 2026)
  ragas     RAGAS Faithfulness (pip install ragas; checked 0.4.3, Jan 2026: metrics moved to ragas.metrics.collections)

The real judges need JUDGE_API_KEY (a CAPPED key, stored as a GitHub secret) and cost money on every pull request:
see estimate_rs(). VERIFY the imports on the day: both libraries rename things between releases.
"""
import os
import re

CRITERIA = ("Check the ACTUAL OUTPUT against the RETRIEVAL CONTEXT. Pass only if every fact in it is supported "
            "by the context AND it answers the question that was asked (not a different one). An honest 'I don't "
            "know, ask HR' passes only when the context does not contain the answer. Do not reward length or a "
            "confident tone.")

REFUSAL = re.compile(r"(?i)don't know|couldn't find|can't say|not in the (hr )?(policies|documents)|please ask hr")
STOP = set("a an the is are was were be do does did i me my we our you your it of to in on at for from with by how "
           "what when where which who can could should will may and or if any much many get have has had this that "
           "per each".split())


def is_refusal(answer):
    return bool(REFUSAL.search(answer or ""))


def _numbers(t):
    return set(re.findall(r"\d+(?:[.,:]\d+)*", t))


def _words(t):
    return {w for w in re.findall(r"[a-z]+", (t or "").lower()) if w not in STOP and len(w) > 2}


class CourseJudge:
    name = "course judge (code, offline, Rs 0)"
    price_per_case_rs = 0.0

    def judge(self, question, answer, contexts):
        """-> ("pass" | "fail", why). contexts = the retrieved texts the answer was allowed to use."""
        ans = re.sub(r"\s*\[\d+\]", "", answer or "").strip()
        ctx = " ".join(contexts or [])
        if is_refusal(ans):
            return "pass", "a refusal (the RULES decide if it should have answered)"
        if not ctx:
            return "fail", "answered with no retrieved text"
        missing = _numbers(ans) - _numbers(ctx)
        if missing:
            return "fail", f"number(s) not in the sources: {', '.join(sorted(missing))}"
        aw = _words(ans)
        unsupported = aw - _words(ctx)
        if aw and len(unsupported) / len(aw) > 0.5:
            return "fail", "most of the answer's words are not in the sources (made up?)"
        return "pass", "supported by the retrieved text"
        # Not checked by code: does it answer THIS question? ('bike' vs 'two-wheeler' fools word matching.)
        # That needs a model judge, or the rules' must-include facts.


class NaiveJudge:
    """What an UNCHECKED LLM judge often does (a course imitation, for judge_check.py only): likes long and
    confident answers, gives credit for words shared with the question, never opens the source."""
    name = "naive judge (imitates LLM-judge biases)"
    CONFIDENT = re.compile(r"(?i)\b(definitely|always|clearly|certainly|guaranteed|of course|absolutely)\b")

    def judge(self, question, answer, contexts=None):
        qw, aw = _words(question), _words(answer)
        score = 0.2 + 0.4 * len(qw & aw) / max(1, len(qw))
        score += min(0.4, len((answer or "").split()) / 60)
        score += 0.2 if self.CONFIDENT.search(answer or "") else 0
        score -= 0.45 if is_refusal(answer) else 0
        return ("pass" if score >= 0.30 else "fail"), f"score {score:.2f}"

    def prefer(self, question, first, second):
        """Pairwise: which answer is better? Biases: the longer one, and the one shown FIRST when close."""
        sa = float(self.judge(question, first)[1].split()[1]) + 0.15     # +0.15: position bias for the first
        sb = float(self.judge(question, second)[1].split()[1])
        return "first" if sa >= sb else "second"


class CoursePairwise:
    def __init__(self):
        self.j = CourseJudge()

    def prefer(self, question, first, second, contexts):
        va = self.j.judge(question, first, contexts)[0] == "pass"
        vb = self.j.judge(question, second, contexts)[0] == "pass"
        if va != vb:
            return "first" if va else "second"
        return "first" if len(first) <= len(second) else "second"      # tie: the shorter one, whatever the order


class DeepEvalJudge:                                      # VERIFY on the day (not run in the build workspace)
    name = "DeepEval GEval"
    price_per_case_rs = None

    def __init__(self):
        from deepeval.metrics import GEval
        from deepeval.test_case import LLMTestCase
        try:
            from deepeval.test_case import SingleTurnParams as P          # newer name (4.x README)
        except ImportError:
            from deepeval.test_case import LLMTestCaseParams as P         # older name
        self.LLMTestCase = LLMTestCase
        self.metric = GEval(name="Supported and on-topic", criteria=CRITERIA, threshold=0.7,
                            evaluation_params=[P.INPUT, P.ACTUAL_OUTPUT, P.RETRIEVAL_CONTEXT],
                            model=os.environ.get("JUDGE_MODEL", "gpt-6-luna"))

    def judge(self, question, answer, contexts):
        tc = self.LLMTestCase(input=question, actual_output=answer, retrieval_context=contexts or ["(nothing)"])
        self.metric.measure(tc)
        return ("pass" if self.metric.is_successful() else "fail"), (self.metric.reason or "")[:120]


class RagasJudge:                                         # VERIFY on the day (not run in the build workspace)
    name = "RAGAS Faithfulness"
    price_per_case_rs = None

    def __init__(self):
        from openai import OpenAI
        from ragas.llms import llm_factory
        from ragas.metrics.collections import Faithfulness
        self.metric = Faithfulness(llm=llm_factory(os.environ.get("JUDGE_MODEL", "gpt-6-luna"),
                                                   client=OpenAI(api_key=os.environ["JUDGE_API_KEY"])))

    def judge(self, question, answer, contexts):
        if is_refusal(answer):
            return ("pass", "refusal") if not contexts else ("fail", "refused with context")
        r = self.metric.score(user_input=question, response=answer, retrieved_contexts=contexts or [""])
        v = getattr(r, "value", r)
        return ("pass" if v >= 0.8 else "fail"), f"faithfulness {v:.2f}"


def get_judge(name=None):
    name = name or os.environ.get("EVAL_JUDGE", "course")
    return {"course": CourseJudge, "deepeval": DeepEvalJudge, "ragas": RagasJudge}[name]()


def estimate_rs(cases, in_tokens=900, out_tokens=120, usd_in=0.10, usd_out=0.50, rate=93):
    """What a real judge costs per CI run: cases x tokens x price (small model; prices from M4/llm/pricing.py,
    checked 15 Dec 2026, Rs 93 per US$). Double it if the app itself calls a paid model in CI."""
    return round(cases * (in_tokens * usd_in + out_tokens * usd_out) / 1e6 * rate, 2)
