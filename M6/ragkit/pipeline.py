"""The ingestion pipeline: parse -> clean -> split -> embed -> store, safe to re-run.

Safe to re-run means:
  * a SHA-256 hash of each file decides what changed; unchanged files are skipped (no embedding cost)
  * a changed file's old chunks are deleted and the new ones written in one transaction
  * a file that disappeared from the folder has its chunks removed
  * a different embedding model forces a full re-ingest (old and new vectors don't mix)
"""
import glob, hashlib, os, re
from . import parse


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def split(text, size=600, overlap=100):
    """Simple fixed-size chunks (in characters) that end at a sentence or word boundary. M6.06 (chunking) does this properly."""
    text = " ".join(text.split())
    out, start = [], 0
    while start < len(text):
        end = min(len(text), start + size)
        if end < len(text):
            cut = max(text.rfind(". ", start, end), text.rfind(" ", start, end))
            if cut > start + size // 2:
                end = cut + 1
        out.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
        while start < len(text) and text[start - 1] != " ":     # start on a word boundary
            start += 1
    return [c for c in out if c]


def load_blocks(path, use_ocr=True, log=print):
    """Text PDFs are parsed; pages with no text layer (scans) go through OCR."""
    doc = os.path.basename(path)
    blocks = parse.parse_pdf(path, doc)
    for b in blocks:
        if b.get("needs_ocr"):
            if not use_ocr:
                continue
            from . import ocr
            text, conf = ocr.ocr_pdf_page(path, b["page"])
            b["text"], b["ocr_conf"] = parse.join_lines(parse.fix_hyphens(text)), round(conf)
            b["source"] = "ocr"
            log(f"    OCR page {b['page']}: {len(text)} characters, mean confidence {conf:.0f}")
    return [b for b in blocks if b["text"]]


def make_chunks(blocks, size=600, overlap=100):
    chunks = []
    for b in blocks:
        for piece in split(b["text"], size, overlap):
            chunks.append({"doc": b["doc"], "page": b["page"], "section": b["section"], "chunk_no": len(chunks),
                           "text": piece, "source": b.get("source", "text")})
    return chunks


def ingest_folder(folder, store, embedder, log=print, use_ocr=True):
    files = sorted(glob.glob(os.path.join(folder, "*.pdf")))
    seen, stats = set(), {"new": 0, "changed": 0, "unchanged": 0, "removed": 0, "chunks_written": 0}
    for path in files:
        doc_id = os.path.basename(path)
        seen.add(doc_id)
        sha = file_sha256(path)
        old = store.get_doc(doc_id)
        if old and old["sha256"] == sha and old["embed_model"] == embedder.model_id:
            stats["unchanged"] += 1
            log(f"  skip     {doc_id} (unchanged, {old['n_chunks']} chunks)")
            continue
        chunks = make_chunks(load_blocks(path, use_ocr, log))
        vectors = embedder.embed([f"{c['section']}: {c['text']}" for c in chunks])
        store.replace_doc(doc_id, path, sha, embedder.model_id, chunks, vectors)
        stats["changed" if old else "new"] += 1
        stats["chunks_written"] += len(chunks)
        log(f"  {'update' if old else 'new':8s} {doc_id}: {len(chunks)} chunks (sha256 {sha[:10]}...)")
    for doc_id in set(store.all_doc_ids()) - seen:
        store.delete_doc(doc_id)
        stats["removed"] += 1
        log(f"  remove   {doc_id} (file is gone)")
    return stats
