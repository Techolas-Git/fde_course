"""The evaluation runner (M6.12): one command, every metric, against the thresholds you agreed with the client.

    run = evaluate(system, golden, thresholds)     -> per-question scores, buckets, latency, Rs, and a summary
    save(run, "runs/hr-pipeline.json")             -> keep every run, so you can compare (compare.py)

Latency here is MODELLED, so it is the same on every laptop:
    0.35 s network (a phone on 4G) + 0.15 s per search + 0.45 s per LLM call (time to first token)
    + output tokens / 60 per second
Measure the real one in your deployed app (time.perf_counter around each request) and put THAT in the report.
Rs per question uses the small-model prices from M6.10 (US$0.10 in / US$0.50 out per 1M tokens, Rs 93 per US$).
"""
import json, os, time
import numpy as np
from judge import answerable
from buckets import bucket, ORDER, FIX_HINT

USD_INR = 93
ANSWER_PRICE = (0.10, 0.50)        # US$ per 1M tokens, the answering model (small)
JUDGE_PRICE = (1.00, 5.00)         # US$ per 1M tokens, a mid-size judge model (if you use an LLM judge)
JUDGE_CALLS = 6                    # faithfulness 2, correctness 1, relevancy 1, context precision 1, recall 1
JUDGE_TOKENS = (1000, 150)         # per judge call, in / out


def modelled_latency(rec):
    return round(0.35 + 0.15 * rec["searches"] + 0.45 * rec["llm_calls"] + rec["tokens_out"] / 60, 2)


def rupees(tin, tout, price=ANSWER_PRICE):
    return (tin * price[0] + tout * price[1]) / 1e6 * USD_INR


def judge_cost_per_question():
    return JUDGE_CALLS * rupees(*JUDGE_TOKENS, price=JUDGE_PRICE)


def evaluate(system, golden, thresholds, judge):
    items = golden["items"]
    rows = []
    t0 = time.perf_counter()
    for it in items:
        rec = system.answer(it)
        sc = judge.score(it, rec)
        lat = modelled_latency(rec)
        b = bucket(it, rec, sc, lat, thresholds["p90_latency_s"])
        rows.append({"id": it["id"], "type": it["type"], "q": it["q"], "user": it.get("user"),
                     "answer": rec["answer"], "refused": rec["refused"], "scores": sc, "latency_s": lat,
                     "rs": round(rupees(rec["tokens_in"], rec["tokens_out"]), 5), "searches": rec["searches"],
                     "bucket": b, "passed": b is None,
                     "cited": sorted({f"{c['chunk']['doc']} s{c['chunk']['section_no']}" for c in rec["claims"]}),
                     "required": [f"{s['doc']} s{s['section']}" for s in it["sources"]]})
    run = {"system": system.name, "judge": judge.name, "golden": golden["meta"]["name"] + " v" + golden["meta"]["version"],
           "size": len(items), "thresholds": thresholds, "rows": rows,
           "wall_seconds": round(time.perf_counter() - t0, 1)}
    run["summary"] = summarise(rows, items, thresholds)
    return run


def _mean(rows, key):
    v = [r["scores"][key] for r in rows if key in r["scores"]]
    return round(float(np.mean(v)), 3) if v else None


def summarise(rows, items, th):
    ans = [r for r, it in zip(rows, items) if answerable(it)]
    no = [r for r, it in zip(rows, items) if not answerable(it)]
    correct_cited = sum(1 for r in ans if r["scores"].get("correctness") == 1 and r["scores"].get("citation_ok") == 1)
    lat = [r["latency_s"] for r in rows]
    s = {
        "correct_with_citation": round(correct_cited / len(ans), 3) if ans else None,
        "refused_when_should": round(sum(r["refused"] for r in no) / len(no), 3) if no else None,
        "wrong_refusals": sum(r["refused"] for r in ans),
        "faithfulness": _mean(rows, "faithfulness"),
        "answer_relevancy": _mean(rows, "answer_relevancy"),
        "context_recall": _mean(ans, "context_recall"),
        "context_precision": _mean(ans, "context_precision"),
        "median_latency_s": round(float(np.median(lat)), 2),
        "p90_latency_s": round(float(np.percentile(lat, 90)), 2),
        "rs_per_question": round(float(np.mean([r["rs"] for r in rows])), 4),
        "judge_rs_per_question": round(judge_cost_per_question(), 3),
        "passed": sum(r["passed"] for r in rows),
        "buckets": {b: sum(1 for r in rows if r["bucket"] == b) for b in ORDER if any(r["bucket"] == b for r in rows)},
        "by_type": {},
    }
    for t in sorted({r["type"] for r in rows}):
        rs = [r for r in rows if r["type"] == t]
        s["by_type"][t] = f"{sum(r['passed'] for r in rs)}/{len(rs)}"
    s["checks"] = {
        "correct_with_citation": s["correct_with_citation"] is not None and s["correct_with_citation"] >= th["correct_with_citation"],
        "refused_when_should": s["refused_when_should"] is None or s["refused_when_should"] >= th["refused_when_should"],
        "faithfulness": s["faithfulness"] >= th["faithfulness"],
        "p90_latency_s": s["p90_latency_s"] <= th["p90_latency_s"],
        "rs_per_question": s["rs_per_question"] <= th["rs_per_question"],
    }
    return s


def save(run, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(run, open(path, "w"), indent=1, ensure_ascii=False, default=str)


def print_summary(run):
    s, th = run["summary"], run["thresholds"]
    ok = lambda k: "PASS" if s["checks"][k] else "FAIL"
    print(f"System: {run['system']}   Golden set: {run['golden']} ({run['size']} questions)   Judge: {run['judge']}")
    print(f"  correct with a correct citation  {s['correct_with_citation']:.0%}   (target >= {th['correct_with_citation']:.0%})  {ok('correct_with_citation')}")
    if s["refused_when_should"] is None:
        print("  refused when it should           NOT TESTED: this golden set has no unanswerable questions")
    else:
        print(f"  refused when it should           {s['refused_when_should']:.0%}   (target {th['refused_when_should']:.0%})  {ok('refused_when_should')}")
    print(f"  faithfulness (claims supported)  {s['faithfulness']:.2f}   (target >= {th['faithfulness']:.2f})  {ok('faithfulness')}")
    print(f"  p90 latency                      {s['p90_latency_s']:.2f} s (target <= {th['p90_latency_s']:.1f} s)  {ok('p90_latency_s')}   median {s['median_latency_s']:.2f} s")
    print(f"  Rs per question                  Rs {s['rs_per_question']:.4f} (target <= Rs {th['rs_per_question']})  {ok('rs_per_question')}")
    print(f"  also: answer relevancy {s['answer_relevancy']:.2f} | context recall {s['context_recall']:.2f} | "
          f"context precision {s['context_precision']:.2f} | wrong refusals {s['wrong_refusals']}")
    print(f"  passed {s['passed']}/{run['size']}   by type: " + ", ".join(f"{k} {v}" for k, v in s["by_type"].items()))
    if s["buckets"]:
        print("  failure buckets: " + ", ".join(f"{b} {n}" for b, n in s["buckets"].items()))
    print(f"  an LLM judge would add about Rs {s['judge_rs_per_question']:.2f} per question "
          f"(Rs {s['judge_rs_per_question'] * run['size']:.0f} per full run)")


def print_failures(run, limit=12):
    print("Failures (first {}):".format(limit))
    for r in [r for r in run["rows"] if not r["passed"]][:limit]:
        print(f"  {r['id']} [{r['type']}] {r['bucket']}: {r['q']}")
        print(f"      answer: {r['answer'][:110]}{'...' if len(r['answer']) > 110 else ''}")
        print(f"      cited: {', '.join(r['cited']) or '-'} | needed: {', '.join(r['required']) or '(refusal)'}")
        print(f"      fix to try: {FIX_HINT[r['bucket']]}")
