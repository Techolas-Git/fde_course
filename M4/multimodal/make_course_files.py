"""Makes the course's receipt images, receipt PDFs, menu PDF and support photos.

Every shop, person and number here is MADE UP. We never use real customer receipts.
Run once (the files are already in the zip; run again only if you change them):
    python3 multimodal/make_course_files.py
"""
import json
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.lib.pagesizes import A4, A6
from reportlab.pdfgen import canvas as pdfcanvas

HERE = os.path.dirname(os.path.abspath(__file__))
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
HAND = "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# merchant, date, receipt_no, items [(name, qty, amount)], gst, payment, style
RECEIPTS = [
    ("Kayal Mart, MG Road, Kochi", "2026-11-03", "KM-55821",
     [("Matta rice 5 kg", 1, 340), ("Coconut oil 1 L", 2, 520), ("Banana chips 250 g", 1, 120)], 49, "UPI", "clean"),
    ("Thrissur Bakery & Sweets", "2026-11-05", "TB/2231",
     [("Plum cake 500 g", 1, 280), ("Unniyappam box", 2, 160), ("Tea", 2, 30)], 24, "Cash", "clean"),
    ("Malabar Medicals, Kozhikode", "2026-11-08", "MM-90417",
     [("Paracetamol 650 strip", 2, 64), ("ORS sachet", 5, 105), ("Bandage roll", 1, 45)], 11, "Card", "clean"),
    ("Hotel Nilavu, Kottayam", "2026-11-09", "HN-0712",
     [("Meals", 2, 240), ("Fish fry", 1, 180), ("Lime juice", 2, 80)], 25, "UPI", "rotated"),
    ("Coffee Corner, Thrissur", "2026-11-12", "CC-3381",
     [("Masala dosa", 2, 140), ("Cutlet", 2, 80), ("Coffee", 3, 75)], 15, "Cash", "clean"),
    ("Kerala Textiles, Kochi", "2026-11-14", "KT-1240",
     [("Kasavu mundu", 1, 850), ("Cotton towel", 2, 390)], 62, "Card", "blurry"),
    ("Nalla Stationery, Ernakulam", "2026-11-18", "NS-77",
     [("Notebook 200 pg", 4, 240), ("Pen pack", 1, 60)], 0, "Cash", "handwritten"),
    ("Green Valley Supermarket, Kakkanad", "2026-11-21", "GV-60442",
     [("Milk 1 L", 2, 112), ("Eggs 12", 1, 96), ("Bread", 1, 45), ("Curd 400 g", 1, 45)], 15, "UPI", "faded"),
    ("Nila Kart (online)", "2026-11-22", "NK-10231",
     [("Kasavu saree", 1, 2333)], 117, "UPI", "pdf"),
    ("Kochi Mobile Care, Palarivattom", "2026-11-26", "KMC-2026-118",
     [("Screen guard", 1, 299), ("Phone cover", 1, 349), ("Fitting charge", 1, 50)], 126, "Card", "pdf"),
]


def money(n):
    return f"{n:,.2f}"


def receipt_lines(r):
    merchant, date, no, items, gst, pay, _ = r
    sub = sum(a for _, _, a in items)
    y, m, d = date.split("-")
    lines = [("C", merchant, True), ("C", "GSTIN 32ABCDE1234F1Z5" if gst else "(no GST)", False), ("-", "", False),
             ("L", f"Bill No: {no}", False), ("L", f"Date: {d}/{m}/{y}", False), ("-", "", False)]
    for name, q, a in items:
        lines.append(("LR", (f"{name} x{q}", money(a)), False))
    lines += [("-", "", False), ("LR", ("Subtotal", money(sub)), False)]
    if gst:
        lines.append(("LR", ("GST", money(gst)), False))
    lines += [("LR", ("TOTAL", "Rs " + money(sub + gst)), True), ("L", f"Paid by: {pay}", False),
              ("-", "", False), ("C", "Thank you! Visit again", False)]
    return lines, sub + gst


def draw_receipt(r, path):
    style = r[-1]
    lines, total = receipt_lines(r)
    W, lh = 640, 40
    H = 120 + lh * len(lines)
    im = Image.new("RGB", (W, H), "#FDFCF7")
    d = ImageDraw.Draw(im)
    hand = style == "handwritten"
    f = ImageFont.truetype(HAND if hand else MONO, 26)
    fb = ImageFont.truetype(HAND if hand else MONOB, 28)
    ink = "#9CA3AF" if style == "faded" else ("#1E3A8A" if hand else "#111827")
    y = 60
    for kind, val, bold in lines:
        ff = fb if bold else f
        if kind == "C":
            d.text((W / 2, y), val, font=ff, fill=ink, anchor="ma")
        elif kind == "L":
            d.text((40, y), val, font=ff, fill=ink)
        elif kind == "LR":
            d.text((40, y), val[0], font=ff, fill=ink)
            d.text((W - 40, y), val[1], font=ff, fill=ink, anchor="ra")
        else:
            d.line([40, y + 18, W - 40, y + 18], fill="#D1D5DB" if not hand else ink, width=2)
        y += lh
    # photo on a table: dark background, a little shadow
    bg = Image.new("RGB", (W + 160, H + 160), "#6B4F3A")
    bg.paste(Image.new("RGB", (W, H), "#3F2E22"), (88, 88))
    bg.paste(im, (80, 80))
    if style == "rotated":
        bg = bg.rotate(9, expand=True, fillcolor="#6B4F3A")
    if style == "blurry":
        bg = bg.filter(ImageFilter.GaussianBlur(3.2))
    if style == "faded":
        bg = bg.filter(ImageFilter.GaussianBlur(0.8))
    bg.save(path, quality=88)
    return total


def pdf_receipt(r, path):
    lines, total = receipt_lines(r)
    c = pdfcanvas.Canvas(path, pagesize=A6)
    w, h = A6
    y = h - 40
    for kind, val, bold in lines:
        c.setFont("Courier-Bold" if bold else "Courier", 9)
        if kind == "C":
            c.drawCentredString(w / 2, y, val)
        elif kind == "L":
            c.drawString(20, y, val)
        elif kind == "LR":
            c.drawString(20, y, val[0])
            c.drawRightString(w - 20, y, val[1])
        else:
            c.line(20, y + 3, w - 20, y + 3)
        y -= 15
    c.save()
    return total


MENU = [("Starters", [("Kappa & fish curry", 160), ("Chicken 65", 210), ("Gobi Manchurian", 150)]),
        ("Mains", [("Kerala meals (veg)", 120), ("Fish meals", 180), ("Malabar chicken biriyani", 220),
                   ("Appam with vegetable stew", 140), ("Kerala parotta (2) with beef roast", 190)]),
        ("Drinks & desserts", [("Sulaimani tea", 25), ("Fresh lime soda", 50), ("Palada payasam", 70)])]


def menu_pdf(path):
    c = pdfcanvas.Canvas(path, pagesize=A4)
    w, h = A4
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(w / 2, h - 70, "Nila Cafe, Fort Kochi")
    c.setFont("Helvetica", 11)
    c.drawCentredString(w / 2, h - 90, "Menu · prices in rupees, GST extra")
    y = h - 140
    for section, dishes in MENU:
        c.setFont("Helvetica-Bold", 15)
        c.drawString(70, y, section)
        y -= 24
        c.setFont("Helvetica", 12)
        for name, price in dishes:
            c.drawString(90, y, name)
            c.drawRightString(w - 90, y, f"{price}")
            y -= 20
        y -= 14
    c.save()


def support_photos():
    os.makedirs(os.path.join(HERE, "photos"), exist_ok=True)
    for name, blur in (("damaged_tumbler.jpg", 0), ("blurry_tumbler.jpg", 9)):
        im = Image.new("RGB", (1600, 1200), "#C9B79C")
        d = ImageDraw.Draw(im)
        # a cardboard box and a steel tumbler with a dent
        d.rectangle([150, 700, 1450, 1150], fill="#A0784F")
        d.polygon([(620, 260), (980, 260), (930, 900), (670, 900)], fill="#D1D5DB", outline="#6B7280", width=6)
        d.ellipse([620, 225, 980, 295], fill="#E5E7EB", outline="#6B7280", width=6)
        d.polygon([(880, 470), (955, 520), (900, 610), (850, 560)], fill="#9CA3AF")       # the dent
        d.line([(870, 480), (930, 600)], fill="#4B5563", width=5)
        # shipping label with personal data: this is why we blur before storing
        d.rectangle([200, 760, 640, 1000], fill="white", outline="#111827", width=4)
        f = ImageFont.truetype(SANS, 34)
        for i, t in enumerate(["TO: Fathima Rasheed", "Ph: 98950 11223", "Kozhikode 673001", "Order NK-10240"]):
            d.text((225, 785 + i * 50), t, font=f, fill="#111827")
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        im.save(os.path.join(HERE, "photos", name), quality=90)


def main():
    rd = os.path.join(HERE, "receipts")
    os.makedirs(rd, exist_ok=True)
    expected = []
    for i, r in enumerate(RECEIPTS, 1):
        merchant, date, no, items, gst, pay, style = r
        fn = f"R{i:02d}.pdf" if style == "pdf" else f"R{i:02d}.jpg"
        total = pdf_receipt(r, os.path.join(rd, fn)) if style == "pdf" else draw_receipt(r, os.path.join(rd, fn))
        expected.append({"file": fn, "style": style, "merchant": merchant, "date": date, "receipt_no": no,
                         "items": [{"name": n, "qty": q, "amount": a} for n, q, a in items],
                         "gst": gst, "total": total, "payment_mode": pay})
    with open(os.path.join(rd, "expected.jsonl"), "w", encoding="utf-8") as f:
        for e in expected:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
    os.makedirs(os.path.join(HERE, "menu"), exist_ok=True)
    menu_pdf(os.path.join(HERE, "menu", "nila_cafe_menu.pdf"))
    support_photos()
    print(f"made {len(RECEIPTS)} receipts, 1 menu, 2 photos")


if __name__ == "__main__":
    main()
