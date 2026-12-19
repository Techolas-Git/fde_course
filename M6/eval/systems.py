"""The systems we evaluate (M6.12). Each one is a function  answer(item) -> record  with everything the judge needs:

    {"answer": text shown to the user, "refused": bool,
     "claims": [{"claim", "chunk"}],          # each sentence and the chunk it cites
     "retrieved": [chunk, ...],               # what the search returned, in rank order (all searches, no repeats)
     "searches": n, "llm_calls": n, "tokens_in": n, "tokens_out": n}

  hr-pipeline : the M6.09 HR assistant (rewrite -> filters -> hybrid + rerank -> one cited answer)
  hr-agent    : the M6.10 HR assistant (router, split, search as a tool, step limit, budget, maths in code)

Your own system (the city guide) only has to return the same record: then the same runner, judge and report work.
"""
import os, sys
HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "retrieval"))
from common import corpus, embedder
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.rerank import CourseReranker
from ragkit.filters import extract_filters
from ragkit.access import load_users
from ragkit.citations import cited_answer
from ragkit.rewrite import translate, looks_manglish, condense
from ragkit.agent import Agent, est_tokens

PROMPT_TOKENS = 150          # system prompt + instructions sent with every answer call


def _add_unique(seen, hits):
    for h in hits:
        if not any(h["id"] == s["id"] for s in seen):
            seen.append(h)


class HRPipeline:
    name = "hr-pipeline"

    def __init__(self, max_sentences=1, min_overlap=0.34):
        self.emb = embedder()
        self.r = Retriever(chunk_corpus(corpus(), "structure"), self.emb)
        self.rr = CourseReranker(self.emb)
        self.users = load_users()
        self.max_sentences, self.min_overlap = max_sentences, min_overlap

    def answer(self, item):
        q = item["q"]
        if item.get("history"):
            q = condense(q, item["history"])
        sq = translate(q) if looks_manglish(q) else q
        filters, _ = extract_filters(sq)
        hits = self.r.search(sq, mode="hybrid", k=3, filters=filters, user=self.users[item.get("user", "anu")],
                             rerank=self.rr)
        import ragkit.citations as C
        res = C.cited_answer(sq, hits, self.emb, max_sentences=self.max_sentences, check_weak=False) \
            if not C.weak_evidence(sq, hits, self.min_overlap) else \
            {"answer": C.REFUSE, "sources": [], "claims": [], "refused": True}
        tin = PROMPT_TOKENS + est_tokens(sq) + sum(est_tokens(h["text"]) for h in hits) + 90   # + the filter call
        tout = est_tokens(res["answer"]) + 15
        return {"answer": res["answer"], "refused": res["refused"],
                "claims": [{"claim": c["claim"], "chunk": c["chunk"]} for c in res["claims"]],
                "retrieved": hits, "searches": 1, "llm_calls": 2 + (sq != q), "tokens_in": tin, "tokens_out": tout}


class RecordingAgent(Agent):
    """The M6.10 agent, unchanged, except that it remembers every chunk its search tool returned."""
    def search_tool(self, query, filters, trace):
        hits = super().search_tool(query, filters, trace)
        _add_unique(self.seen, hits)
        return hits


class HRAgent(HRPipeline):
    name = "hr-agent"

    def answer(self, item):
        q = item["q"]
        if item.get("history"):
            q = condense(q, item["history"])
        ag = RecordingAgent(self.r, self.emb, self.rr, user=self.users[item.get("user", "anu")])
        ag.seen = []
        text, parts, trace = ag.run(q)
        claims, refused_parts = [], 0
        for _, res in parts:
            if res is None or res["refused"]:
                refused_parts += 1
                continue
            claims += [{"claim": c["claim"], "chunk": c["chunk"]} for c in res["claims"]]
        refused = bool(parts) and refused_parts == len(parts)
        kinds = [k for k, _ in trace.steps]
        return {"answer": text, "refused": refused or not parts, "claims": claims, "retrieved": ag.seen,
                "searches": kinds.count("search"),
                "llm_calls": sum(kinds.count(k) for k in ("route", "filters", "plan", "translate", "answer")),
                "tokens_in": trace.tokens_in + PROMPT_TOKENS, "tokens_out": trace.tokens_out,
                "computed": "calculate" in kinds}


SYSTEMS = {"hr-pipeline": HRPipeline, "hr-agent": HRAgent}
