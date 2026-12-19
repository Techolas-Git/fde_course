"""Running the same golden set through DeepEval (main) or RAGAS (shown briefly) - M6.12.

Facts checked 17 Dec 2026 (both libraries change often: check again before class):
  DeepEval 4.3.7 (1 Dec 2026), Python >= 3.10, `pip install -U deepeval`. RAG metrics: FaithfulnessMetric,
    AnswerRelevancyMetric, ContextualPrecisionMetric, ContextualRecallMetric, ContextualRelevancyMetric.
    A test case is LLMTestCase(input, actual_output, expected_output, retrieval_context). LLM-as-judge is the
    default eval mode; DeepEval also offers "hybrid" and "system_one" modes that use its own Jev model.
  RAGAS 0.4.4 (14 Nov 2026), `pip install ragas`; judge set with llm_factory("<model>", client=...). RAG metrics
    include Faithfulness, ContextPrecision, ContextRecall, ResponseRelevancy, FactualCorrectness.
Both need a judge model (an API key and money - about Rs 1 per question with a mid-size model, see runner.py).
Neither runs offline here: run_deepeval / run_ragas are EXPECTED · VERIFY for the trainer dry run.

  python3 eval/frameworks.py export eval/runs/hr-agent.json    # writes the test cases both libraries need (offline)
  python3 eval/frameworks.py deepeval eval/runs/hr-agent.json  # needs deepeval + OPENAI_API_KEY (or another judge)
  python3 eval/frameworks.py ragas eval/runs/hr-agent.json     # needs ragas + a judge LLM
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, ".."))


def cases_from_run(run, golden_path="data/hr_eval/golden_hr_v1.json"):
    """One row per golden question: what the framework needs. retrieval_context = the text of the chunks we cited
    (or retrieved, for refusals)."""
    golden = {g["id"]: g for g in json.load(open(golden_path))["items"]}
    from systems import SYSTEMS
    system = SYSTEMS[run["system"]]()
    rows = []
    for r in run["rows"]:
        g = golden[r["id"]]
        rec = system.answer(g)
        ctx = [c["chunk"].get("parent_text") or c["chunk"]["text"] for c in rec["claims"]] or \
              [c["text"] for c in rec["retrieved"]]
        rows.append({"id": r["id"], "input": g["q"], "actual_output": rec["answer"], "expected_output": g["expected"],
                     "retrieval_context": ctx})
    return rows


def run_deepeval(rows, model="gpt-4.1"):
    from deepeval import evaluate                                   # EXPECTED · VERIFY (not installed here)
    from deepeval.test_case import LLMTestCase
    from deepeval.metrics import (FaithfulnessMetric, AnswerRelevancyMetric, ContextualPrecisionMetric,
                                  ContextualRecallMetric)
    cases = [LLMTestCase(input=r["input"], actual_output=r["actual_output"], expected_output=r["expected_output"],
                         retrieval_context=r["retrieval_context"]) for r in rows]
    metrics = [FaithfulnessMetric(threshold=0.9, model=model), AnswerRelevancyMetric(threshold=0.7, model=model),
               ContextualPrecisionMetric(threshold=0.7, model=model), ContextualRecallMetric(threshold=0.7, model=model)]
    return evaluate(test_cases=cases, metrics=metrics)


def run_ragas(rows, model="gpt-4o-mini"):
    from openai import AsyncOpenAI                                  # EXPECTED · VERIFY (not installed here)
    from ragas import evaluate, EvaluationDataset
    from ragas.llms import llm_factory
    from ragas.metrics import Faithfulness, ContextPrecision, ContextRecall, FactualCorrectness
    llm = llm_factory(model, client=AsyncOpenAI())
    data = EvaluationDataset.from_list([{"user_input": r["input"], "response": r["actual_output"],
                                         "reference": r["expected_output"], "retrieved_contexts": r["retrieval_context"]}
                                        for r in rows])
    return evaluate(dataset=data, metrics=[Faithfulness(llm=llm), ContextPrecision(llm=llm), ContextRecall(llm=llm),
                                           FactualCorrectness(llm=llm)])


if __name__ == "__main__":
    cmd, path = sys.argv[1], sys.argv[2]
    rows = cases_from_run(json.load(open(path)))
    if cmd == "export":
        out = "eval/runs/framework_cases.json"
        json.dump(rows, open(out, "w"), indent=1, ensure_ascii=False)
        print(f"wrote {len(rows)} test cases to {out}")
        r = rows[0]
        print(f"example: input={r['input']!r}\n  actual_output={r['actual_output'][:70]!r}...\n"
              f"  expected_output={r['expected_output'][:70]!r}\n  retrieval_context=[{len(r['retrieval_context'])} passages]")
    else:
        try:
            print(run_deepeval(rows) if cmd == "deepeval" else run_ragas(rows))
        except ImportError as e:
            print(f"{cmd} is not installed here ({e}). Install it on a machine with internet and an API key "
                  f"(spending cap on!), then run again. Scores from an LLM judge need the human check first.")
