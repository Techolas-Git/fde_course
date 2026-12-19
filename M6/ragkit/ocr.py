"""OCR for scanned pages and forms with Tesseract, plus the simple clean-up that makes it much better.

Install: Tesseract 5 with English and Malayalam data (Ubuntu: sudo apt install tesseract-ocr tesseract-ocr-mal).
Python:  pip install pytesseract opencv-python-headless
"""
import difflib, re, subprocess, tempfile, os
import numpy as np
import cv2
import pytesseract


def load_gray(path):
    return cv2.imread(path, cv2.IMREAD_GRAYSCALE)


def find_skew(gray, max_deg=5, step=0.25):
    """Try small rotations; the right one makes text lines sharpest (row sums vary the most)."""
    small = cv2.resize(gray, None, fx=0.4, fy=0.4)
    ink = (small < 160).astype(np.float32)
    h, w = ink.shape
    best, best_score = 0.0, -1
    for a in np.arange(-max_deg, max_deg + step, step):
        M = cv2.getRotationMatrix2D((w / 2, h / 2), a, 1)
        rows = cv2.warpAffine(ink, M, (w, h)).sum(axis=1)
        score = rows.var()
        if score > best_score:
            best, best_score = float(a), score
    return best


def rotate(gray, angle):
    h, w = gray.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1)
    return cv2.warpAffine(gray, M, (w, h), flags=cv2.INTER_CUBIC, borderValue=255)


def remove_lines(bw, length=60):
    """Remove long horizontal and vertical lines (form boxes, underlines) from a black-on-white image.
    Straight underlines that touch the writing confuse Tesseract more than anything else on a form."""
    inv = 255 - bw
    h = cv2.morphologyEx(inv, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (length, 1)))
    v = cv2.morphologyEx(inv, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, length)))
    lines = cv2.dilate(cv2.bitwise_or(h, v), cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3)))
    return cv2.bitwise_or(bw, lines)


def cleanup(gray, lines=True):
    """Straighten, even out the lighting, make it black-and-white, remove form lines, remove speckles."""
    angle = find_skew(gray)
    g = rotate(gray, angle)
    bg = cv2.medianBlur(g, 41)                                 # the paper, without the text
    g = cv2.divide(g, bg, scale=255)                           # removes shadows and grey paper
    _, bw = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if lines:
        bw = remove_lines(bw)
    return cv2.medianBlur(bw, 3), angle


def ocr(gray, lang="eng", psm=6):
    """Return (text, mean word confidence 0-100, words with their confidence)."""
    cfg = f"--psm {psm}"
    d = pytesseract.image_to_data(gray, lang=lang, config=cfg, output_type=pytesseract.Output.DICT)
    words = [(t, float(c)) for t, c in zip(d["text"], d["conf"]) if t.strip() and float(c) >= 0]
    text = pytesseract.image_to_string(gray, lang=lang, config=cfg)
    conf = sum(c for _, c in words) / len(words) if words else 0.0
    return text, conf, words


def best_match(value, text):
    """How well does a known value appear in the OCR text? 1.0 = exactly. Uses the closest window of words."""
    v = " ".join(value.lower().split())
    toks = text.lower().split()
    n = max(1, len(v.split()))
    best = 0.0
    for size in (n - 1, n, n + 1):
        if size < 1:
            continue
        for i in range(0, max(1, len(toks) - size + 1)):
            cand = " ".join(toks[i:i + size])
            best = max(best, difflib.SequenceMatcher(None, v, cand).ratio())
    return best


def pdf_page_to_image(pdf_path, page, dpi=200):
    """Render one PDF page to a grayscale image (needs poppler's pdftoppm)."""
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-gray", "-png", "-f", str(page), "-l", str(page),
                        pdf_path, os.path.join(d, "p")], check=True)
        f = [x for x in os.listdir(d) if x.endswith(".png")][0]
        return load_gray(os.path.join(d, f))


def ocr_pdf_page(pdf_path, page, lang="eng"):
    gray = pdf_page_to_image(pdf_path, page)
    bw, angle = cleanup(gray)
    text, conf, _ = ocr(bw, lang=lang)
    return text, conf
