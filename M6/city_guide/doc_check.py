"""Check a design doc (M6.11) or handover doc (M6.15) against the marking guide BEFORE the founder sees it.

  python3 city_guide/doc_check.py design data/deliverables/design_doc_weak.md
  python3 city_guide/doc_check.py handover data/deliverables/handover_doc_strong.md
  python3 city_guide/doc_check.py changelog data/deliverables/design_doc_v1_1.md     # after the change (M6.16)

It checks what code CAN check: length (2 pages = about 900 words), the sections, numbers where numbers belong,
Rs cost, licences, the success metric, plain language. It cannot tell whether your reasons are good: that is
the founder's review. A doc that fails here will fail the review; one that passes here can still fail it.
"""
import re, sys

PAGE_WORDS = 450                       # about one page of A4 at 11 pt with a table or two

DESIGN = [  # (marking-guide line, points, test)
    ("Architecture diagram and flow", 2, lambda t: bool(re.search(r"->|→|```", t)) and bool(re.search(r"(?i)ingest", t))),
    ("Sources with licences, attribution, update plan", 2,
     lambda t: bool(re.search(r"(?i)licen[cs]e|cc by|permission", t)) and bool(re.search(r"(?i)updated|weekly|monthly|re-ingest", t))),
    ("Retrieval choices justified by measurements", 2,
     lambda t: bool(re.search(r"\d+ of \d+|\d\.\d\d|\d+%", t)) and bool(re.search(r"(?i)measured|questions", t))),
    ("Evaluation tied to the success metric", 2,
     lambda t: bool(re.search(r"(?i)success", t)) and bool(re.search(r"(?i)golden|threshold", t))),
    ("Risks, monthly cost in Rs, 2 pages or fewer", 2,
     lambda t: bool(re.search(r"(?i)risk", t)) and bool(re.search(r"Rs\s?[\d,]+", t)) and len(t.split()) <= 2 * PAGE_WORDS),
]
HANDOVER = [
    ("How to run and deploy", 2, lambda t: bool(re.search(r"(?i)deploy", t)) and bool(re.search(r"(?i)run|start|open", t))),
    ("Updating sources and re-ingesting", 2, lambda t: bool(re.search(r"(?i)re-?ingest|ingest", t)) and bool(re.search(r"(?i)source", t))),
    ("Re-running the evaluation and what the thresholds mean", 2,
     lambda t: bool(re.search(r"(?i)scoreboard|evaluation|golden", t)) and bool(re.search(r"(?i)pass|fail|target|threshold", t))),
    ("Monitoring, known limits and cost", 2,
     lambda t: bool(re.search(r"(?i)limit", t)) and bool(re.search(r"Rs\s?[\d,]+", t)) and bool(re.search(r"(?i)watch|monitor|log", t))),
    ("Usable by a non-engineer, 2 pages or fewer", 2,
     lambda t: len(t.split()) <= 2 * PAGE_WORDS and jargon(t) <= 3),
]
CHANGELOG = [
    ("A change log table", 3, lambda t: bool(re.search(r"(?im)^#+\s*change log", t)) and t.count("|") >= 10),
    ("A new version after 1.0, with what changed", 3, lambda t: bool(re.search(r"\|\s*1\.[1-9]\s*\|", t))),
    ("Why: the agreed change, not just 'client asked'", 2, lambda t: bool(re.search(r"(?i)change impact note|option [abc]|agreed", _log(t)))),
    ("Impact in numbers (days, seconds, Rs or golden questions)", 2,
     lambda t: bool(re.search(r"(?i)\+?\d+ (build )?days?|\d+(\.\d)? s\b|Rs \d|\d+ golden", _log(t)))),
]


def _log(t):
    """Only the change-log part of the doc (empty if there is none)."""
    m = re.search(r"(?im)^#+\s*change log", t)
    return t[m.end():] if m else ""

JARGON = r"(?i)\b(hnsw|ef_construction|bm25|cross-encoder|alembic|uvicorn|systemd|backoff|k=60|embeddings? dimensions|kubernetes)\b"


def jargon(t):
    return len(re.findall(JARGON, t))


def check(kind, path):
    t = open(path).read()
    rules = {"design": DESIGN, "handover": HANDOVER, "changelog": CHANGELOG}[kind]
    words = len(t.split())
    print(f"{path}: {words} words (about {words / PAGE_WORDS:.1f} pages), jargon words: {jargon(t)}")
    total = 0
    for name, pts, test in rules:
        ok = test(t)
        total += pts if ok else 0
        print(f"  [{'x' if ok else ' '}] {name} ({pts})")
    print(f"  code check: {total}/10. The founder's review decides the real score.")
    return total


if __name__ == "__main__":
    check(sys.argv[1], sys.argv[2])
