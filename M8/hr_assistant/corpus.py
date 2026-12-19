"""Load the course HR documents (made-up company: Nilaveli Softworks) and cut them into sections.

Each chunk keeps its metadata: title, version, status, access groups, section. Only status=current is served.
"""
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "hr_corpus"


def tables_to_sentences(text):
    """Markdown table rows → one sentence per row with the headers ('Casual leave (CL): Days per year 12; ...'),
    so a row is searchable and quotable on its own."""
    out, header = [], None
    for line in text.split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.strip().startswith("|") else None
        if cells is None:
            header = None
            out.append(line)
        elif all(set(c) <= set("-: ") for c in cells):
            continue
        elif header is None:
            header = cells
        else:
            out.append(f"{cells[0]}: " + "; ".join(f"{h} {c}" for h, c in zip(header[1:], cells[1:])) + ".")
    return "\n".join(out)


def load_chunks(path=DATA):
    manifest = json.loads((path / "manifest.json").read_text())
    chunks = []
    for fname, meta in manifest.items():
        if meta.get("status") != "current":
            continue
        text = (path / fname).read_text()
        parts = re.split(r"(?m)^## ", text)
        for part in parts[1:]:
            heading, _, body = part.partition("\n")
            chunks.append({"id": f"{fname}#{len(chunks)}", "doc": fname, "title": meta["title"],
                           "version": meta.get("version"), "section": heading.strip(), "text": tables_to_sentences(body.strip()),
                           "access": meta.get("access", ["all"])})
    return chunks
