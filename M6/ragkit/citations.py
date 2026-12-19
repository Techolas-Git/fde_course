"""Cited answers (M6.09): every claim points to the chunk it came from, and we CHECK that the chunk says it.

  cited_answer()   - builds an answer from the best sentences, with [1], [2] markers and a source list.
                     Extractive (offline): it quotes, so it cannot invent; an LLM version uses CITE_PROMPT.
  check_claim()    - code check: are the claim's numbers in the cited text, and most of its important words?
  LLM_CHECK_PROMPT - the second check for claims that are reworded: ask a model "does this source support it?"
  conflicts()      - two versions of the same document (or two sources) give different numbers: say it out loud.
  weak_evidence()  - refuse or hedge instead of answering from a poor match.
"""
import re
import numpy as np
from .lexical import tokens
from .rerank import SYN

REFUSE = "I couldn't find this in the HR documents you can see. Please ask HR (hr@nilaveli.example)."

CITE_PROMPT = """Answer the staff question using ONLY the numbered sources.
After every sentence put the number of the source it comes from, like [2]. Use only numbers from the list.
If the sources don't answer the question, reply exactly: I couldn't find this in the HR documents.
If two sources disagree, say so and say which one is newer. Keep it to 1-3 sentences."""

LLM_CHECK_PROMPT = """Source: {source}
Claim: {claim}
Does the source fully support the claim? Reply with one word: SUPPORTED, PARTLY or NOT_SUPPORTED."""


def label(c):
    v = f" v{c['version']}" if c.get("version") else ""
    return f"{c.get('title', c['doc'])}{v}, section {c['section_no']} ({c['section']})"


def _table_rows(block):
    """A Markdown table -> one sentence per row, with the column names: 'Casual leave (CL): days per year 12; ...'."""
    lines = [ln.strip().strip("|") for ln in block.splitlines() if ln.strip() and not ln.strip().startswith("|---")]
    head = [h.strip() for h in lines[0].split("|")]
    out = []
    for ln in lines[1:]:
        cells = [x.strip() for x in ln.split("|")]
        pairs = "; ".join(f"{h.lower()} {v}" for h, v in zip(head[1:], cells[1:]))
        out.append(f"{cells[0]}: {pairs}.")
    return out


def _sentences(text):
    out = []
    for p in re.split(r"\n\s*\n", text):
        p = p.strip()
        if not p:
            continue
        if p.startswith("|"):
            out += _table_rows(p)
        else:
            out += [s.strip() for s in re.split(r"(?<=[.!?])\s+", p) if len(s.strip()) > 12]
    return out


def _body(c):
    """Chunk text without the 'Title - Section' line that structure chunks start with."""
    text = c.get("parent_text") or c["text"]
    first, _, rest = text.partition("\n")
    return rest if rest and " - " in first and c["section"] in first else text


def _overlap(qt, st):
    """How many question words (or their synonyms) a sentence contains."""
    return sum(1 for w in qt if w in st or any(x in st for x in SYN.get(w, [])))


def weak_evidence(question, chunks, min_overlap=0.34):
    """True when the best chunk shares too few of the question's important words (or their stems)."""
    if not chunks:
        return True
    q = set(tokens(question))
    if not q:
        return False
    best = 0.0
    for c in chunks[:3]:
        t = set(tokens(c.get("parent_text") or c["text"]))
        stems = {w[:5] for w in t}
        best = max(best, sum(1 for w in q if w in t or w[:5] in stems or any(x in t for x in SYN.get(w, [])))
                   / len(q))
    return best < min_overlap


def cited_answer(question, chunks, embedder, max_sentences=1, check_weak=True):
    """Extractive cited answer. Returns {"answer", "sources", "claims", "refused"}."""
    if check_weak and weak_evidence(question, chunks):
        return {"answer": REFUSE, "sources": [], "claims": [], "refused": True}
    cands = [(s, c) for c in chunks[:3] for s in _sentences(_body(c))]
    if not cands:
        return {"answer": REFUSE, "sources": [], "claims": [], "refused": True}
    qv = embedder.embed([question])[0]
    S = 0.5 * (embedder.embed([s for s, _ in cands]) @ qv)
    qt = tokens(question)
    S = S + 0.4 * np.array([_overlap(qt, set(tokens(s))) for s, _ in cands])
    rank_of = {id(c): i for i, c in enumerate(chunks[:3])}
    S = S + np.array([0.3 - 0.15 * rank_of[id(c)] for _, c in cands])      # trust the reranker's order a little
    order = np.argsort(-S)
    picked = [cands[order[0]]] + [cands[i] for i in order[1:max_sentences]          # a 2nd sentence only if nearly
              if S[i] >= 0.9 * S[order[0]] and set(tokens(cands[i][0])) & set(qt)]  # as good AND on topic
    sources, claims, parts = [], [], []
    for s, c in picked:
        lab = label(c)
        if lab not in sources:
            sources.append(lab)
        n = sources.index(lab) + 1
        claims.append({"claim": s, "source_no": n, "chunk": c})
        parts.append(f"{s} [{n}]")
    return {"answer": " ".join(parts), "sources": sources, "claims": claims, "refused": False}


def check_claim(claim, source_text):
    """Code check. SUPPORTED: every number in the claim is in the source and >= 60% of its words are too.
    Cheap and strict; reworded claims need the LLM check as well."""
    nums = re.findall(r"\d+(?:[.,]\d+)?", claim)
    missing = [n for n in nums if not re.search(rf"(?<![\d.,]){re.escape(n)}(?![\d])", source_text)]   # whole numbers only
    words = [w for w in tokens(claim) if not w.isdigit()]
    st = set(tokens(source_text))
    stems = {w[:5] for w in st}
    share = sum(1 for w in words if w in st or w[:5] in stems) / max(1, len(words))
    if missing:
        return "NOT_SUPPORTED", f"numbers not in the source: {', '.join(missing)}"
    if share >= 0.6:
        return "SUPPORTED", f"{share:.0%} of the words are in the source"
    if share >= 0.3:
        return "PARTLY", f"only {share:.0%} of the words are in the source: ask the LLM check"
    return "NOT_SUPPORTED", f"only {share:.0%} of the words are in the source"


def conflicts(chunks):
    """Chunks with the same title and section from different versions/documents, whose numbers differ."""
    out = []
    by_key = {}
    for c in chunks:
        by_key.setdefault((c.get("title"), c["section"]), []).append(c)
    for (title, sec), cs in by_key.items():
        versions = {c.get("version") for c in cs}
        if len(versions) > 1:
            nums = {c.get("version"): re.findall(r"\b\d+\b", c["text"])[:6] for c in cs}
            if len({tuple(v) for v in nums.values()}) > 1:
                newest = max(cs, key=lambda c: c.get("effective", ""))
                out.append(f"'{title}' section '{sec}' differs between versions {sorted(versions)}; "
                           f"v{newest['version']} (from {newest.get('effective')}) is the one that applies.")
    return out


def format_answer(res, extra_notes=()):
    lines = [res["answer"]]
    for note in extra_notes:
        lines.append(f"Note: {note}")
    if res["sources"]:
        lines.append("Sources:")
        lines += [f"  [{i}] {s}" for i, s in enumerate(res["sources"], 1)]
    return "\n".join(lines)
