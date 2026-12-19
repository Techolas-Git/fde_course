"""Turn PDFs and web pages into clean blocks of text that remember where they came from.

Every block is a dict: {"doc", "page", "section", "text"}  (web blocks use "url" instead of "page").
Citations depend on this metadata, so never throw it away.
"""
import re
from collections import Counter

import pdfplumber
from pypdf import PdfReader


# ───────────── step 1: raw text per page (keep the page number!) ─────────────
def pages_pypdf(path):
    return [{"page": i + 1, "text": p.extract_text() or ""} for i, p in enumerate(PdfReader(path).pages)]


def pages_plumber(path):
    with pdfplumber.open(path) as pdf:
        return [{"page": i + 1, "text": p.extract_text() or ""} for i, p in enumerate(pdf.pages)]


# ───────────── step 2: remove repeated headers and footers ─────────────
def _shape(line):
    """'Page 3 of 4' and 'Page 1 of 4' have the same shape once digits are hidden."""
    return re.sub(r"\d+", "#", line.strip().lower())


def find_repeated_lines(pages, min_share=0.6):
    """Lines (by shape) that appear on at least 60% of pages are headers or footers."""
    if len(pages) < 2:
        return set()
    counts = Counter()
    for p in pages:
        counts.update({_shape(l) for l in p["text"].splitlines() if l.strip()})
    return {s for s, n in counts.items() if n / len(pages) >= min_share}


def drop_lines(text, shapes):
    return "\n".join(l for l in text.splitlines() if _shape(l) not in shapes)


# ───────────── step 3: clean up the text ─────────────
def fix_hyphens(text):
    """'con-\\nsistently' -> 'consistently'.  Keeps real hyphens such as 'comp-off' mid-line."""
    return re.sub(r"(\w)-\n(\w)", r"\1\2", text)


def join_lines(text):
    """Join wrapped lines into paragraphs; keep blank lines as paragraph breaks."""
    paras = [re.sub(r"\s*\n\s*", " ", p).strip() for p in re.split(r"\n\s*\n", text)]
    return "\n\n".join(p for p in paras if p)


def clean(text, repeated=frozenset()):
    return fix_hyphens(drop_lines(text, repeated)).strip()


# ───────────── step 4: sections from bold headings ─────────────
def headings_by_page(path, bold_marker="Bold", min_size=11.5):
    """Find heading lines: text set in a bold font at least min_size points tall."""
    out = {}
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            lines = {}
            for ch in page.chars:
                if bold_marker in ch["fontname"] and ch["size"] >= min_size:
                    lines.setdefault(round(ch["top"]), []).append(ch)
            out[i + 1] = [(top, "".join(c["text"] for c in sorted(chs, key=lambda c: c["x0"])).strip())
                          for top, chs in sorted(lines.items())]
    return out


# ───────────── step 5: two-column pages ─────────────
def _lines(page):
    """Group words into lines by their vertical position."""
    rows = {}
    for w in page.extract_words():
        rows.setdefault(round(w["top"] / 3), []).append(w)
    return [sorted(ws, key=lambda w: w["x0"]) for _, ws in sorted(rows.items())]


def column_band(page, margin=60):
    """Find a 2-column band: an empty vertical gutter near the middle that many lines have words on BOTH sides of.
    Returns (gutter_x, band_top, band_bottom) or None for a normal 1-column page."""
    lines = [l for l in _lines(page) if margin < l[0]["top"] < page.height - margin]
    mid = page.width / 2
    best = None
    for x in range(int(mid - 70), int(mid + 40), 2):
        split = [l for l in lines if not any(w["x0"] - 6 < x < w["x1"] + 6 for w in l)
                 and any(w["x1"] < x for w in l) and any(w["x0"] > x for w in l)]
        if len(split) >= 6 and (best is None or len(split) > len(best[1])):
            best = (x, split)
    if not best:
        return None
    x, split = best
    # the band runs from the first split line down through every line that doesn't cross the gutter
    # (a column can end with a line that has words on one side only)
    crosses = lambda l: any(w["x0"] - 6 < x < w["x1"] + 6 for w in l)
    start = lines.index(split[0])
    end = start
    while end + 1 < len(lines) and not crosses(lines[end + 1]):
        end += 1
    return x, split[0][0]["top"] - 2, max(w["bottom"] for w in lines[end]) + 2


def page_text_columns(page):
    """Read a 2-column page in the right order: text above the band, left column, right column, text below."""
    band = column_band(page)
    if band is None:
        return page.extract_text() or "", False
    x, top, bottom = band
    parts = [page.crop((0, 0, page.width, top)).extract_text(),
             page.crop((0, top, x, bottom)).extract_text(),
             page.crop((x, top, page.width, bottom)).extract_text(),
             page.crop((0, bottom, page.width, page.height)).extract_text()]
    return "\n\n".join(p for p in parts if p), True       # blank lines keep the columns as separate paragraphs


# ───────────── step 6: tables ─────────────
def tables_on_page(page):
    """1) A fully ruled table (grid lines): pdfplumber finds it directly.
    2) A table with only horizontal rules (common in Word exports): use the rules as rows and
       the gaps between header words as columns."""
    t = page.extract_tables()
    if t:
        return t
    rules = sorted(l["top"] for l in page.lines
                   if abs(l["top"] - l["bottom"]) < 1 and (l["x1"] - l["x0"]) > 0.5 * page.width
                   and 60 < l["top"] < page.height - 60)
    if len(rules) < 3:
        return []
    area = page.crop((40, rules[0] - 22, page.width - 40, rules[-1] + 2))
    words = area.extract_words()
    head = sorted([w for w in words if w["top"] < rules[0] - 2], key=lambda w: w["x0"])
    if not head:
        return []
    starts = [head[0]["x0"]]
    for a, b in zip(head, head[1:]):
        if b["x0"] - a["x1"] > 12:
            starts.append(b["x0"])
    cols = [s - 3 for s in starts] + [max(w["x1"] for w in words) + 2]
    rows = area.extract_table({"vertical_strategy": "explicit", "explicit_vertical_lines": cols,
                               "horizontal_strategy": "explicit", "explicit_horizontal_lines": [rules[0] - 22] + rules})
    return [[r for r in rows if any(r)]] if rows else []


def table_to_sentences(rows):
    """['Leave type','Days per year',...] + ['Casual leave (CL)','12',...] ->
    'Casual leave (CL): Days per year 12; Carry forward No; Notice needed 1 working day.'
    One sentence per row keeps each fact together, so search and citations work on tables too."""
    head, body = rows[0], rows[1:]
    out = []
    for r in body:
        cells = [(h or "").replace("\n", " ").strip() for h in head]
        vals = [(v or "").replace("\n", " ").strip() for v in r]
        out.append(f"{vals[0]}: " + "; ".join(f"{h} {v}" for h, v in zip(cells[1:], vals[1:]) if v) + ".")
    return out


def text_with_tables_as_sentences(page):
    """Page text with the (single) table replaced by one sentence per row, in its place."""
    tables = tables_on_page(page)
    if not tables or len(tables[0]) < 2:
        return None
    found = page.find_tables() or []
    if found:
        x0, top, x1, bottom = found[0].bbox
    else:
        rules = sorted(l["top"] for l in page.lines if abs(l["top"] - l["bottom"]) < 1
                       and (l["x1"] - l["x0"]) > 0.5 * page.width and 60 < l["top"] < page.height - 60)
        top, bottom = rules[0] - 22, rules[-1] + 2
    above = page.crop((0, 0, page.width, top)).extract_text() or ""
    below = page.crop((0, bottom, page.width, page.height)).extract_text() or ""
    return "\n".join([above, "", *table_to_sentences(tables[0]), "", below])


# ───────────── the full PDF parser ─────────────
def parse_pdf(path, doc_name=None):
    """Return page-tagged, section-tagged clean blocks for a text PDF. Pages with no text are flagged for OCR."""
    doc_name = doc_name or path.split("/")[-1]
    heads = headings_by_page(path)
    with pdfplumber.open(path) as pdf:
        raw = []
        for i, page in enumerate(pdf.pages):
            text, two_col = page_text_columns(page)
            if not two_col:
                text = text_with_tables_as_sentences(page) or text
            raw.append({"page": i + 1, "text": text, "two_col": two_col})
    repeated = find_repeated_lines(raw)
    blocks, section = [], ""
    for p in raw:
        text = clean(p["text"], repeated)
        if len(text) < 20:
            blocks.append({"doc": doc_name, "page": p["page"], "section": section, "text": "", "needs_ocr": True})
            continue
        # split the page at headings so each block knows its section
        titles = [t for _, t in heads.get(p["page"], [])]
        parts, cur = [], []
        for line in text.splitlines():
            if line.strip() in titles:
                if cur:
                    parts.append((section, "\n".join(cur)))
                section, cur = line.strip(), []
            else:
                cur.append(line)
        if cur:
            parts.append((section, "\n".join(cur)))
        for sec, body in parts:
            body = join_lines(body)
            if body:
                blocks.append({"doc": doc_name, "page": p["page"], "section": sec, "text": body})
    return blocks
