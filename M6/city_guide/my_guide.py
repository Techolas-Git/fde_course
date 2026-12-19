"""YOUR city travel guide, sprint 1 (M6.14). Start here; this file runs, but badly - on purpose.

What it does now (the baseline):  fixed-size chunks, vector search only, the first sentence of the top chunk,
never refuses, no metadata, no progress, no cache. Run the scoreboard to see how badly:

  python3 city_guide/scoreboard.py --guide my_guide

Sprint 1 checklist (do them ONE at a time and re-run the scoreboard after each):
  [ ] S1 chunks by section (structure), keeping the metadata: category, area, season, source_url, last_updated
  [ ] S2 hybrid search + rerank (M6.07); a retrieval check on your 20 questions
  [ ] S3 metadata filters from the question (area, category, monsoon months -> season), checked (M6.06)
  [ ] S4 citations on every answer, with the source name and last-updated date (M6.09)
  [ ] S5 refuse when the evidence is weak, and refuse bookings / out-of-scope questions politely
  [ ] S6 short, phone-friendly answers: 1-2 sentences, under 45 words, the number first
  [ ] S7 Manglish / Hindi in English letters -> English search words (M6.09)
  [ ] S8 progress messages while it works, a cache for repeat searches, a 5-second latency budget
The record answer() returns is the one eval/systems.py describes, so the same judge scores every guide.
"""
import re
from common import corpus, embedder
from ragkit.chunking import chunk_corpus
from ragkit.retriever import Retriever
from ragkit.agent import est_tokens


class MyGuide:
    name = "my-guide (baseline)"

    def __init__(self, **kw):
        self.emb = embedder()
        self.r = Retriever(chunk_corpus(corpus(), "fixed"), self.emb)        # TODO S1

    def answer(self, item):
        q = item["q"]                                                         # TODO S7: translate first
        hits = self.r.search(q, mode="vector", k=3)                           # TODO S2, S3
        top = hits[0]
        first = re.split(r"(?<=[.!?])\s+", top["text"])[0]
        text = f"{first} [1]"                                                 # TODO S4, S5, S6
        return {"answer": text, "refused": False,
                "claims": [{"claim": first, "chunk": top}], "retrieved": hits,
                "searches": 1, "llm_calls": 1, "tokens_in": 150 + sum(est_tokens(h["text"]) for h in hits),
                "tokens_out": est_tokens(text)}


GUIDE = MyGuide
