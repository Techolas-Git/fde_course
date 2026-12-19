"""The query pipeline: embed the question -> find similar chunks -> answer with page citations, or say "I don't know".

Two answer modes:
  extractive (default, offline): picks the sentences from the top chunks that best match the question and quotes
             them with citations. No LLM, so it can never make anything up - but it can't rephrase either.
  llm:       sends the top chunks to an LLM with strict instructions (answer only from the sources, cite pages,
             say you couldn't find it otherwise). Needs an API key; see call_llm().
"""
import os, re
import numpy as np

NOT_FOUND = "I couldn't find that in this document."

SYSTEM_PROMPT = """You answer staff questions using ONLY the sources below.
Rules:
1. Every sentence of your answer ends with its citation in square brackets, like [HR_Leave_Policy.pdf p.2].
2. If the sources do not contain the answer, reply exactly: I couldn't find that in this document.
3. Do not use outside knowledge. Do not guess numbers, dates or names.
4. Keep it short: 1-3 sentences."""


STOP = set("""a an the is are was were be do does did i me my we our you your it its of to in on at for from with by
about how what when where which who whom why can could should would will shall may might must there their this that these
those and or not no if then than any some much many get got have has had am per as up out into over under after before
again tell please know need policy company staff employee employees rules rule happens happen doesn don isn long
take give want like does""".split())


def keywords(question):
    return [w for w in re.findall(r"[a-z]+", question.lower()) if len(w) > 2 and w not in STOP]


def has_evidence(question, hits):
    """A cheap guard against confident nonsense: at least half of the important words of the question (or words
    with the same first 5 letters, so approve/approves match) must appear in the best chunk."""
    text = hits[0]["text"].lower() if hits else ""        # the best chunk must contain them
    words = set(re.findall(r"[a-z]+", text))
    stems = {w[:5] for w in words}
    kws = keywords(question)
    found = [k for k in kws if k in words or k[:5] in stems]
    return (len(found) >= max(1, len(kws) / 2)), kws        # at least half of the important words


def cite(hit):
    return f"[{hit['doc']} p.{hit['page']}]"


def retrieve(question, store, embedder, k=4):
    q = embedder.embed([question])[0]
    return store.search(q, k=k, model_id=embedder.model_id)


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n\s*\n", text) if len(s.strip()) > 15]


def extractive_answer(question, hits, embedder, max_sentences=2):
    cands = [(s, h) for h in hits[:3] for s in sentences(h["text"])]
    if not cands:
        return NOT_FOUND, []
    S = embedder.embed([f"{h['section']}: {s}" for s, h in cands]) @ embedder.embed([question])[0]
    kws = keywords(question)
    S = S + 0.15 * np.array([sum(k[:5] in s.lower() for k in kws) for s, _ in cands])   # prefer sentences with question words
    order = np.argsort(-S)[:max_sentences]
    picked = [cands[i] for i in sorted(order, key=lambda i: -S[i])]
    text = " ".join(f"{s} {cite(h)}" for s, h in picked)
    return text, [h for _, h in picked]


def build_prompt(question, hits):
    src = "\n\n".join(f"SOURCE {cite(h)} (section: {h['section']})\n{h['text']}" for h in hits)
    return SYSTEM_PROMPT, f"{src}\n\nQUESTION: {question}"


def call_llm(system, user, model=None):
    """Any chat-completions style API. Set LLM_URL, LLM_KEY, LLM_MODEL (course defaults: see Setup Guide)."""
    import requests
    r = requests.post(os.environ["LLM_URL"], timeout=60, headers={"Authorization": f"Bearer {os.environ['LLM_KEY']}"},
                      json={"model": model or os.environ.get("LLM_MODEL"), "temperature": 0,
                            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


def answer(question, store, embedder, threshold=0.25, k=4, mode="extractive"):
    """Returns a dict: answer text, the citations, the best score, and whether we refused."""
    hits = retrieve(question, store, embedder, k)
    best = hits[0]["score"] if hits else 0.0
    ok, _ = has_evidence(question, hits)
    if best < threshold or not ok:
        return {"answer": NOT_FOUND, "citations": [], "best_score": best, "refused": True, "hits": hits,
                "why": "low similarity" if best < threshold else "no question words in the sources"}
    if mode == "llm":
        system, user = build_prompt(question, hits)
        text = call_llm(system, user)
        used = [h for h in hits if cite(h) in text]
        return {"answer": text, "citations": [cite(h) for h in used], "best_score": best,
                "refused": text.startswith("I couldn't find"), "hits": hits}
    text, used = extractive_answer(question, hits, embedder)
    return {"answer": text, "citations": sorted({cite(h) for h in used}), "best_score": best, "refused": False, "hits": hits}
