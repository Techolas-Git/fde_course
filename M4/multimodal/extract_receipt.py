"""STARTER (practice mini-project). Receipt photo or PDF -> validated JSON -> PostgreSQL (M4.12: practice mini-project).

    python3 multimodal/extract_receipt.py                       # offline stand-in reader, all 10 receipts
    python3 multimodal/extract_receipt.py --provider claude     # a real vision model (needs a key)

Steps for each file:
  1. PDF?  Try to read its TEXT first (pdfplumber). Text is cheaper and more exact than an image.
  2. Otherwise shrink the photo (long edge 1024 px) and send it as an image part.
  3. Ask for JSON matching receipt_schema.Receipt; check it with Pydantic.
  4. Invalid? Retry ONCE with the error message. Still invalid? Save it marked needs_review.
  5. Save to the receipts table (UNIQUE source_file, so a re-run doesn't duplicate rows).
"""
import argparse
import base64
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from PIL import Image
from pydantic import ValidationError

from coursedb import connect
from llm.tools import Text
from multimodal.receipt_schema import RECEIPT_SCHEMA, Receipt

DSN = os.getenv("EXPENSES_DB", "postgresql://receipt_app:receipt_pw_change_me@localhost/expenses")
PROMPT = ("Read this receipt and reply with ONLY a JSON object with these keys: merchant, date (YYYY-MM-DD; "
          "Indian receipts print DD/MM/YYYY), receipt_no, items (name, qty, amount = line total), gst (null if "
          "no GST line), total, payment_mode (Cash, UPI, Card or Unknown). If you cannot read a value, use null. "
          "Do not guess numbers.")


def pdf_text(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        return "\n".join(page.extract_text() or "" for page in pdf.pages).strip()


def image_part(path, max_side=1024):
    im = Image.open(path).convert("RGB")
    im.thumbnail((max_side, max_side))            # keeps the shape; never makes it bigger
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=85)
    return {"type": "image", "media_type": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode()}, im.size


def build_parts(path):
    """TODO 1: return (parts, how).
    PDF with more than 40 characters of text -> one text part (PROMPT + the text inside <receipt_text> tags), how="pdf-text".
    Scanned PDF -> a {"type": "pdf"} part + the PROMPT, how="pdf-scan".
    Photo -> image_part(path) + the PROMPT, how=f"image {w}x{h}"."""
    raise NotImplementedError


class FakeReader:
    """Offline stand-in: returns fixed readings (fake_readings.json), including the
    mistakes real models make on blurry, handwritten and faded receipts. NOT a model."""
    provider, model = "scripted", "fake-vision"

    def __init__(self):
        self.readings = json.load(open(os.path.join(HERE, "fake_readings.json"), encoding="utf-8"))
        self.tries = {}

    def read(self, path, parts, retry_note=None):
        f = os.path.basename(path)
        n = self.tries[f] = self.tries.get(f, 0) + 1
        options = self.readings[f]
        return json.dumps(options[min(n, len(options)) - 1])


class ModelReader:
    def __init__(self, provider):
        from llm.tool_providers import get_tool_model
        self.m = get_tool_model(provider)
        self.provider, self.model = self.m.provider, self.m.model

    def read(self, path, parts, retry_note=None):
        transcript = [Text("user", parts)]
        if retry_note:
            transcript.append(Text("user", f"Your JSON was rejected: {retry_note}. Look again and reply with corrected JSON only."))
        return self.m.turn(transcript, system="You extract data from receipts. Reply with JSON only.").text


def parse(raw):
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.strip("`").removeprefix("json").strip()
    return Receipt.model_validate_json(raw)


def extract(path, reader):
    """TODO 2: read -> parse() -> on ValidationError retry ONCE with the first error message
    (reader.read(path, parts, retry_note=...)) -> still invalid? return the raw dict with status "needs_review".
    Return (record, how, status, why) where status is "ok", "ok after retry" or "needs_review"."""
    raise NotImplementedError


def save(db, path, rec, status):
    """TODO 3: INSERT into receipts (see multimodal/receipts_setup.sql). Use ON CONFLICT (source_file) so a
    re-run updates instead of duplicating. Set needs_review = true when status is "needs_review"."""
    raise NotImplementedError


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="fake")
    ap.add_argument("--files", nargs="*")
    a = ap.parse_args()
    reader = FakeReader() if a.provider == "fake" else ModelReader(a.provider)
    rd = os.path.join(HERE, "receipts")
    files = a.files or sorted(f for f in os.listdir(rd) if f.startswith("R"))
    db = connect(DSN)
    out = {}
    for f in files:
        rec, how, status, why = extract(os.path.join(rd, f), reader)
        save(db, f, rec, status)
        d = rec.model_dump(mode="json") if isinstance(rec, Receipt) else rec
        out[f] = d
        note = f"  ({why})" if why else ""
        print(f"{f}  {how:<17} {status:<15} total {d['total']:>8}{note}")
    json.dump(out, open(os.path.join(HERE, "extracted.json"), "w"), indent=1, ensure_ascii=False)
    cols, rows = db.query("SELECT count(*), count(*) FILTER (WHERE needs_review) FROM receipts")
    print(f"\nreceipts table: {rows[0][0]} rows, {rows[0][1]} marked needs_review")


if __name__ == "__main__":
    main()
