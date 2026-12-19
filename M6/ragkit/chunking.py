"""Chunking strategies (M6.06). Every chunk is a dict that KEEPS its metadata:

    {"id", "doc", "section_no", "section", "text", "strategy", ...document metadata (version, access, ...)}

Strategies:
  fixed      - every N characters with an overlap, ignoring headings (what M6.03's split() did)
  structure  - one chunk per section (split at paragraphs only if a section is long); tables stay whole
  sentence   - groups of a few sentences, never across a section
  parent_child - small "child" chunks (2 sentences) are searched; the answer uses the whole "parent" section
"""
import json, os, re

SECTION_RE = re.compile(r"^##\s+(\d+)\.\s+(.*)$")


def load_corpus(folder="data/hr_corpus"):
    """Read the Markdown documents and their manifest (version, status, access, department, location...)."""
    manifest = json.load(open(os.path.join(folder, "manifest.json")))
    docs = []
    for name, meta in manifest.items():
        docs.append({"doc": name, "text": open(os.path.join(folder, name)).read(), **meta})
    return docs


def sections(doc):
    """Split a Markdown document into its numbered sections. Text before the first '## n.' is section 0."""
    out, cur = [], {"section_no": 0, "section": doc.get("title", doc["doc"]), "lines": []}
    for line in doc["text"].splitlines():
        m = SECTION_RE.match(line)
        if m:
            out.append(cur)
            cur = {"section_no": int(m.group(1)), "section": m.group(2).strip(), "lines": []}
        elif not line.startswith("# "):
            cur["lines"].append(line)
    out.append(cur)
    return [{"section_no": s["section_no"], "section": s["section"], "text": "\n".join(s["lines"]).strip()}
            for s in out if "\n".join(s["lines"]).strip()]


def _meta(doc):
    return {k: v for k, v in doc.items() if k not in ("text",)}


def _paras(text):
    """Paragraphs; a Markdown table (consecutive | lines) counts as ONE paragraph so it is never cut."""
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def sentence_split(text):
    """Sentences; table rows are kept as one 'sentence' each block."""
    out = []
    for p in _paras(text):
        if p.startswith("|"):
            out.append(p)
        else:
            out += [s.strip() for s in re.split(r"(?<=[.!?])\s+", p) if s.strip()]
    return out


def fixed(doc, size=300, overlap=60):
    """Fixed size in characters over the WHOLE document, ignoring headings. The section label is the
    section where the chunk starts, so a chunk can silently run into the next section."""
    secs = sections(doc)
    flat, starts = "", []
    for s in secs:
        starts.append((len(flat), s))
        flat += s["text"].replace("\n", " ") + " "
    chunks, pos = [], 0
    while pos < len(flat):
        end = min(len(flat), pos + size)
        if end < len(flat):
            cut = flat.rfind(" ", pos, end)
            end = cut if cut > pos + size // 2 else end
        sec = [s for st, s in starts if st <= pos][-1]
        chunks.append({**_meta(doc), "section_no": sec["section_no"], "section": sec["section"],
                       "text": flat[pos:end].strip(), "strategy": "fixed"})
        if end >= len(flat):
            break
        pos = max(end - overlap, pos + 1)
        while pos < len(flat) and flat[pos - 1] != " ":
            pos += 1
    return chunks


def structure(doc, max_chars=900):
    """One chunk per section; a long section is split at paragraph breaks. Tables are never cut.
    The section title is put at the top of the chunk text, so the chunk makes sense on its own."""
    chunks = []
    for s in sections(doc):
        buf = ""
        for p in _paras(s["text"]):
            if buf and len(buf) + len(p) > max_chars:
                chunks.append((s, buf))
                buf = ""
            buf = (buf + "\n\n" + p).strip()
        if buf:
            chunks.append((s, buf))
    return [{**_meta(doc), "section_no": s["section_no"], "section": s["section"],
             "text": f"{doc['title']} - {s['section']}\n{t}", "strategy": "structure"} for s, t in chunks]


def sentence(doc, n=3):
    """Groups of n sentences, never crossing a section boundary."""
    chunks = []
    for s in sections(doc):
        sents = sentence_split(s["text"])
        for i in range(0, len(sents), n):
            chunks.append({**_meta(doc), "section_no": s["section_no"], "section": s["section"],
                           "text": " ".join(sents[i:i + n]), "strategy": "sentence"})
    return chunks


def parent_child(doc, n=2):
    """Children (n sentences) carry their parent's full text in 'parent_text'. Search children, answer with parents."""
    chunks = []
    for s in sections(doc):
        parent = f"{doc['title']} - {s['section']}\n{s['text']}"
        sents = sentence_split(s["text"])
        for i in range(0, len(sents), n):
            chunks.append({**_meta(doc), "section_no": s["section_no"], "section": s["section"],
                           "text": " ".join(sents[i:i + n]), "parent_text": parent, "strategy": "parent_child"})
    return chunks


STRATEGIES = {"fixed": fixed, "structure": structure, "sentence": sentence, "parent_child": parent_child}


def chunk_corpus(docs, strategy="structure", **kw):
    out = []
    for d in docs:
        out += STRATEGIES[strategy](d, **kw)
    for i, c in enumerate(out):
        c["id"] = i
    return out
