"""Retrieve → prompt → model → check citations. Refuse when nothing relevant is found (M6.04 habit)."""
import re

from tracing import get_client

from .model_client import chat

SYSTEM = ("You answer questions about Nilaveli Softworks HR policies using ONLY the numbered context. "
          "Cite every fact as [n]. If the context does not answer the question, say you don't know and suggest HR.")
PRICE_PER_1K = {"course-small": 0.02, "course-large": 0.20}   # course rupee prices per 1,000 tokens (made up)


def ask(settings, index, user, question, system=None, prompt_version="built-in", k=3, extra_chunks=()):
    lf = get_client()                                   # TRACING=off: a tracer that records nothing (M8.12)
    guard = getattr(settings, "guardrails", False)      # M8.14
    if guard:
        from guardrails.checks import BLOCKED, check_input
        with lf.start_as_current_observation(as_type="guardrail", name="input check") as g:
            ok, why = check_input(question)
            g.update(output={"ok": ok, "reason": why})
        if not ok:
            return {"answer": BLOCKED, "sources": [], "contexts": [], "refused": True, "usage": {}, "rupees": 0.0,
                    "prompt_version": prompt_version, "guardrail": "input: " + why}
    with lf.start_as_current_observation(as_type="span", name="search", input={"k": k}) as sp:
        hits = index.search(question, user["groups"], k=k)
        hits += [c for c in extra_chunks if set(c["access"]) & set(user["groups"])]   # e.g. an uploaded document
        sp.update(output={"hits": [f"{h['doc']} / {h['section']}" for h in hits]})
    dropped = 0
    if guard and hits:
        from guardrails.checks import clean_context
        hits, dropped = clean_context(hits)
    if not hits:
        return {"answer": "I couldn't find this in the HR policies you can see. Please ask HR.", "sources": [],
                "contexts": [], "refused": True, "usage": {}, "rupees": 0.0, "prompt_version": prompt_version}
    context = "\n".join(f"[{i}] {h['title']} v{h['version']}, {h['section']}: {h['text']}" for i, h in enumerate(hits, 1))
    with lf.start_as_current_observation(as_type="generation", name="model", model=settings.model_name,
                                         input={"question": question, "chunks": len(hits)}) as gen:
        out = chat(settings, [{"role": "system", "content": system or SYSTEM},
                              {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"}])
        tokens = out["usage"].get("total_tokens", 0)
        rupees = round(tokens / 1000 * PRICE_PER_1K.get(settings.model_name, 0.02), 4)
        gen.update(output=out["text"], model=out["model"], cost_details={"total_rs": rupees},
                   usage_details={"input": out["usage"].get("prompt_tokens", 0),
                                  "output": out["usage"].get("completion_tokens", 0)})
    with lf.start_as_current_observation(as_type="span", name="check citations") as ck:
        cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", out["text"]) if 0 < int(n) <= len(hits)})
        ck.update(output={"cited": cited})
    text, note = out["text"], None
    if guard:
        from guardrails.checks import check_output
        with lf.start_as_current_observation(as_type="guardrail", name="output check") as g:
            ok, why, text = check_output(question, out["text"], [h["text"] for h in hits])
            g.update(output={"ok": ok, "reason": why, "context_sentences_dropped": dropped})
        if not ok:
            cited, note = [], "output: " + why
        elif why != "ok":
            note = "output: " + why
    return {"answer": text, "refused": not cited, "contexts": [h["text"] for h in hits], "guardrail": note,
            "sources": [f"[{n}] {hits[n-1]['title']} v{hits[n-1]['version']}, {hits[n-1]['section']}" for n in cited],
            "usage": out["usage"], "rupees": rupees, "model_ms": out["ms"], "prompt_version": prompt_version}
