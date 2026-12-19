"""The slow job for the HR assistant: ingest one policy document (parse, split into chunks, index).
In class it reads the course HR corpus; a real one would also call an embedding model, which is where
TransientError (the model service busy) comes from."""
import json
from pathlib import Path

from hr_assistant.corpus import tables_to_sentences
from jobs.jobq import TransientError

CORPUS = Path(__file__).resolve().parent.parent / "data" / "hr_corpus"


class FlakyEmbedder:
    """Fails the first `fail_times` calls with 'busy', then works: like a model service under load."""
    def __init__(self, fail_times=0, down_for=()):
        self.left, self.down_for = fail_times, set(down_for)

    def embed(self, chunks, file=""):
        if file in self.down_for:
            raise TransientError("embedding service timed out")
        if self.left > 0:
            self.left -= 1
            raise TransientError("embedding service busy (503)")
        return len(chunks)


def make_handler(embedder):
    def ingest_document(payload):
        path = CORPUS / payload["file"]
        if not path.is_file():                           # a poison job: retrying won't help
            raise ValueError(f"no such document: {payload['file']}")
        text = path.read_text(encoding="utf-8")
        if not text.startswith("# "):
            raise ValueError("not a policy document (no title line)")
        chunks = [c for c in tables_to_sentences(text).split("\n## ") if c.strip()]
        return {"file": payload["file"], "chunks": len(chunks), "embedded": embedder.embed(chunks, payload["file"])}
    return ingest_document


def corpus_files():
    return sorted(json.loads((CORPUS / "manifest.json").read_text()))
