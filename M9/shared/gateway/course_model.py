"""The course stand-in model: rules, not a neural network. Same answer every run, no key, no cost.

It reads the numbered context in the prompt, picks the sentences that share the most words with the question,
and cites them. If nothing overlaps enough it says it doesn't know. Good enough to build and test a production
setup around; real quality comes from a real model behind the gateway (M8.08).
"""
import os
import re
import time

STOP = set("a an the is are was were be do does did i me my we our you your it of to in on at for from with by how "
           "what when where which who can could should will may and or if any much many get have has had this that".split())


def _words(t):
    return {w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in STOP and len(w) > 1}


def _count_tokens(text):
    return max(1, round(len(text.split()) * 1.3))


def complete(model, messages):
    """Follows one instruction from the system prompt, so prompt versions matter (M8.09): it cites [n] only when
    the system prompt asks for citations (a prompt with no system message keeps the old behaviour: cite)."""
    system = " ".join(m["content"] for m in messages if m.get("role") == "system")
    cite = (not system) or ("cite" in system.lower())
    prompt = messages[-1]["content"]
    q = prompt.split("Question:")[-1]
    qw = _words(q)
    best = []
    ctx = prompt.split("Question:")[0]
    for m in re.finditer(r"(?ms)^\[(\d+)\] (.*?)(?=^\[\d+\] |\Z)", ctx):
        n, body = m.group(1), m.group(2)
        text = body.split(": ", 1)[-1]
        for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z])|\n", text):
            sent = sent.strip(" -")
            overlap = len(qw & _words(sent))
            if overlap and len(sent) > 3:
                best.append((overlap, -len(best), sent, n))
    best.sort(reverse=True)
    if not best or best[0][0] < max(1, (len(qw) + 1) // 2):
        answer = "I don't know from the policies I was given. Please ask HR."
    else:
        picked = best[:2] if model == "course-large" else best[:1]
        answer = " ".join(f"{s.rstrip('.')}." + (f" [{n}]" if cite else "") for _, _, s, n in picked)
    pt = sum(_count_tokens(m["content"]) for m in messages)
    ct = _count_tokens(answer)
    delay = os.environ.get("COURSE_MODEL_DELAY")        # "ms per input token,ms per output token": act slow like
    if delay:                                           # a real model (M8.12-M8.13 demos); unset = instant
        per_in, per_out = (float(x) for x in delay.split(","))
        time.sleep((pt * per_in + ct * per_out) / 1000)
    return {"id": f"course-{int(time.time()*1000)}", "object": "chat.completion", "model": model,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": answer}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": pt, "completion_tokens": ct, "total_tokens": pt + ct}}
