"""M6.02 demo: what goes wrong when you parse PDFs naively, and how to fix each problem.

Run:  python3 parsing/parse_demo.py [step]     steps: naive, headers, columns, table, sections, all
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pdfplumber
from ragkit import parse

HR = "data/hr_policies/"
step = sys.argv[1] if len(sys.argv) > 1 else "all"

if step in ("naive", "all"):
    print("== 1. Naive: pypdf text of page 1 (Leave Policy) ==")
    print(parse.pages_pypdf(HR + "HR_Leave_Policy.pdf")[0]["text"][:420])
    print("...\n")

if step in ("headers", "all"):
    pages = parse.pages_pypdf(HR + "HR_Leave_Policy.pdf")
    rep = parse.find_repeated_lines(pages)
    print("== 2. Lines repeated on most pages (header/footer shapes) ==")
    for s in sorted(rep):
        print("  ", s)
    before = sum(len(p["text"]) for p in pages)
    after = sum(len(parse.clean(p["text"], rep)) for p in pages)
    print(f"characters before: {before}, after removing them: {after}")
    print("hyphen fix:", repr("fairly and con-\nsistently"), "->", repr(parse.fix_hyphens("fairly and con-\nsistently")), "\n")

if step in ("columns", "all"):
    print("== 3. Two-column page (Travel policy, page 2) ==")
    with pdfplumber.open(HR + "HR_Travel_Reimbursement_Policy.pdf") as pdf:
        page = pdf.pages[1]
        naive = page.extract_text().splitlines()
        print("naive reading order (first 4 body lines):")
        for l in naive[2:6]:
            print("   ", l)
        fixed, two = parse.page_text_columns(page)
        print(f"2-column band found (gutter x, top, bottom) = {tuple(round(v) for v in parse.column_band(page))}")
        print("fixed order (first 4 body lines):")
        for l in [x for x in fixed.splitlines() if x.strip()][2:6]:
            print("   ", l)
    print()

if step in ("table", "all"):
    print("== 4. Table on page 1 of the Leave Policy ==")
    with pdfplumber.open(HR + "HR_Leave_Policy.pdf") as pdf:
        for t in parse.tables_on_page(pdf.pages[0])[:1]:
            for row in t:
                print("  ", row)
    print()

if step in ("sections", "all"):
    print("== 5. Clean, tagged blocks (first 4 of the Leave Policy) ==")
    blocks = parse.parse_pdf(HR + "HR_Leave_Policy.pdf")
    for b in blocks[:4]:
        print(f"  p{b['page']} | {b['section'][:28]:28s} | {b['text'][:60]}...")
    print(f"total blocks: {len(blocks)}")
    w = parse.parse_pdf(HR + "HR_WFH_and_Conduct_Policy.pdf")
    print("WFH policy pages needing OCR:", [b["page"] for b in w if b.get("needs_ocr")])
