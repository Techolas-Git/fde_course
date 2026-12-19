"""Make every course document for M6.01–M6.05 (all fictional, made for the course; no real people or companies).

Run:  python3 tools/make_course_docs.py        (writes into data/)

Makes:
  data/hr_policies/   3 HR policy PDFs for "Nilaveli Softworks", a fictional Kochi IT company
                      (repeated headers/footers, a 2-column page, tables, hyphenated line breaks, one scanned page)
  data/forms/         10 scanned forms (leave applications + reimbursement claims, 3 with Malayalam labels)
                      + forms_truth.json (the values that were typed in, for measuring OCR errors)
  data/messy/         3 messy PDFs for the parsing lab
  data/web/           a course-made travel page with menus, ads and a footer + a robots.txt
"""
import json, os, random, io
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
DV = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Body", DV + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("BodyB", DV + "DejaVuSans-Bold.ttf"))
W, H = A4
COMPANY = "Nilaveli Softworks Pvt. Ltd."
random.seed(22)


def mk(*p):
    path = os.path.join(ROOT, *p)
    os.makedirs(path, exist_ok=True)
    return path


# ───────────────────────── PDF helpers ─────────────────────────
class PolicyPDF:
    """A text PDF with a repeated header and footer on every page."""

    def __init__(self, path, header, total_pages):
        self.c = rl_canvas.Canvas(path, pagesize=A4, invariant=1)   # invariant: same input -> same bytes
        self.header, self.total, self.page = header, total_pages, 0
        self.c.setTitle(header)
        self.c.setAuthor(COMPANY + " (fictional, course-made)")
        self.new_page()

    def new_page(self):
        if self.page:
            self.c.showPage()
        self.page += 1
        c = self.c
        c.setFont("BodyB", 9)
        c.drawString(50, H - 40, COMPANY)
        c.setFont("Body", 9)
        c.drawRightString(W - 50, H - 40, self.header)
        c.line(50, H - 46, W - 50, H - 46)
        c.line(50, 50, W - 50, 50)
        c.drawString(50, 38, "Confidential - internal use only")
        c.drawRightString(W - 50, 38, f"Page {self.page} of {self.total}")
        self.y = H - 80

    def heading(self, t, size=13):
        self.c.setFont("BodyB", size)
        self.c.drawString(50, self.y, t)
        self.y -= size + 10

    def para(self, lines, size=10.5, x=50, lead=15):
        self.c.setFont("Body", size)
        for ln in lines:
            self.c.drawString(x, self.y, ln)
            self.y -= lead
        self.y -= 6

    def table(self, rows, widths, x=50, size=9.5, rh=20):
        c = self.c
        for ri, row in enumerate(rows):
            cx = x
            if ri == 0:
                c.setFillGray(0.85)
                c.rect(x, self.y - 6, sum(widths), rh, fill=1, stroke=0)
                c.setFillGray(0)
            for ci, cell in enumerate(row):
                c.setFont("BodyB" if ri == 0 else "Body", size)
                c.drawString(cx + 4, self.y, str(cell))
                cx += widths[ci]
            c.line(x, self.y - 6, x + sum(widths), self.y - 6)
            self.y -= rh
        self.y -= 10

    def save(self):
        self.c.save()


def leave_policy(out):
    p = PolicyPDF(out, "HR Policy Manual v3.2 - Leave Policy", 4)
    p.heading("Leave Policy", 18)
    p.para(["Effective from 1 April 2026. Applies to all permanent employees of Nilaveli Softworks,",
            "Infopark Phase 2, Kakkanad, Kochi. Contract staff follow the terms in their contract."])
    p.heading("1. Purpose")
    p.para(["This policy explains the types of leave you can take, how many days you get each",
            "year, and how to apply. Managers use it to approve or reject requests fairly and con-",
            "sistently across teams. Questions about this policy go to hr@nilaveli.example."])
    p.heading("2. Leave types and entitlement")
    p.para(["The leave year runs from 1 April to 31 March. Entitlement for each leave type is below."])
    p.table([["Leave type", "Days per year", "Carry forward", "Notice needed"],
             ["Casual leave (CL)", "12", "No", "1 working day"],
             ["Sick leave (SL)", "10", "Up to 20 days", "Inform by 10 am"],
             ["Earned leave (EL)", "18", "Up to 45 days", "3 working days"],
             ["Bereavement leave", "5", "No", "None"]], [140, 100, 110, 140])
    p.para(["Sick leave of more than 2 consecutive days needs a medical certificate from a regis-",
            "tered doctor. Earned leave can be encashed only when you leave the company."])
    p.new_page()
    p.heading("3. Applying for leave")
    p.para(["Apply in the HR portal (People Hub) before the leave starts, except for sick leave and",
            "bereavement leave. Your reporting manager approves or rejects the request within",
            "2 working days. If the manager does not respond in 2 working days, the request goes",
            "to the department head. Leave taken without approval is marked as loss of pay (LOP)."])
    p.para(["If the HR portal is down, fill in the paper Leave Application Form (Form HR-07) and",
            "hand it to your manager. HR enters it into the portal within 3 working days."])
    p.heading("4. Maternity and paternity leave")
    p.para(["Women employees get 26 weeks of paid maternity leave for the first two children, as",
            "the Maternity Benefit Act requires, and 12 weeks for a third child. Paternity leave is",
            "10 working days, to be taken within 3 months of the child's birth or adoption.",
            "Apply at least 8 weeks before the expected date, using Form HR-09."])
    p.new_page()
    p.heading("5. Leave during probation")
    p.para(["During the 6-month probation period you earn 1 day of casual leave for each completed",
            "month. Earned leave starts after you are confirmed. Sick leave is available from day",
            "one. Probation can be extended by up to 3 months if you are on leave for more than",
            "15 working days during probation."])
    p.heading("6. Public holidays")
    p.para(["The company follows 12 public holidays a year, published by HR every March. If a",
            "public holiday falls during your leave, it is not counted as a leave day."])
    p.heading("7. Compensatory off")
    p.para(["If you work on a weekend or public holiday with your manager's written approval, you",
            "get one compensatory off (comp-off) day. Comp-off must be used within 60 days or it",
            "lapses. Comp-off cannot be encashed."])
    p.new_page()
    p.heading("8. Long leave and sabbatical")
    p.para(["After 5 years of service you can ask for an unpaid sabbatical of up to 6 months for",
            "study or family care. The department head and HR head must both approve it. Your",
            "role is held for you; benefits are paused during the sabbatical."])
    p.heading("9. Changes to this policy")
    p.para(["HR reviews this policy every year. Changes are announced by email and on People Hub",
            "at least 30 days before they take effect. The latest version on People Hub is the",
            "one that applies."])
    p.save()


def travel_policy(out, metro_da="Rs 2,500"):
    p = PolicyPDF(out, "HR Policy Manual v3.2 - Travel and Reimbursement", 3)
    p.heading("Travel and Reimbursement Policy", 18)
    p.para(["Effective from 1 April 2026. Covers business travel and day-to-day expense claims."])
    p.heading("1. Who approves travel")
    p.para(["Your reporting manager approves domestic travel. International travel needs the",
            "department head and the finance head. Book through the travel desk at least 7 days",
            "ahead; late bookings need a short reason in the request."])
    p.heading("2. Daily allowance (DA) by city class")
    p.table([["City class", "Examples", "Daily allowance", "Hotel limit / night"],
             ["Metro", "Bengaluru, Mumbai, Delhi", metro_da, "Rs 6,000"],
             ["Tier 2", "Kochi, Coimbatore, Pune", "Rs 1,800", "Rs 4,000"],
             ["Tier 3", "All other towns", "Rs 1,200", "Rs 2,500"]], [90, 170, 110, 120])
    p.para(["The daily allowance covers food and local transport for each full day away. For a",
            "half day (less than 12 hours away) you get half the daily allowance."])
    # Page 2: two-column layout
    p.new_page()
    c = p.c
    c.setFont("BodyB", 13)
    c.drawString(50, p.y, "3. Local travel and claims")
    p.y -= 26
    left = ["3.1 Local travel. Use of your own",
            "car for work trips is paid at Rs 12",
            "per km; a two-wheeler at Rs 6 per",
            "km. Write the start point, end",
            "point and purpose of each trip in",
            "the claim. Taxi and auto fares are",
            "paid at actual cost with a receipt.",
            "",
            "3.2 Meals with clients. Business",
            "meals with clients are paid up to",
            "Rs 1,500 per person, with the",
            "client's name on the claim.",
            "",
            "3.3 Internet and phone. Staff on",
            "the work-from-home roster get",
            "Rs 1,000 a month for internet."]
    right = ["3.4 Submitting a claim. Submit",
             "claims in People Hub within 30",
             "days of the expense. Claims after",
             "30 days need the department",
             "head's approval. Attach a clear",
             "photo or scan of every receipt.",
             "",
             "3.5 Paper claims. If People Hub is",
             "down, use the paper Expense",
             "Reimbursement Claim (Form FN-03).",
             "",
             "3.6 Payment. Approved claims are",
             "paid with the next salary if they",
             "are approved before the 20th of",
             "the month."]
    y0 = p.y
    c.setFont("Body", 10.5)
    for i, ln in enumerate(left):
        c.drawString(50, y0 - i * 15, ln)
    for i, ln in enumerate(right):
        c.drawString(W / 2 + 10, y0 - i * 15, ln)
    p.y = y0 - max(len(left), len(right)) * 15 - 20
    p.heading("4. What is not reimbursed")
    p.para(["Alcohol, fines (including traffic fines), personal entertainment and upgrades to a",
            "higher travel class without approval are not reimbursed."])
    p.new_page()
    p.heading("5. Advances")
    p.para(["For trips longer than 3 days you can ask for a travel advance of up to 75% of the",
            "expected cost. Settle the advance within 15 days of returning, with receipts."])
    p.heading("6. Lost receipts")
    p.para(["If a receipt is lost, fill in a self-declaration in People Hub. Self-declared expenses",
            "are limited to Rs 500 per claim and Rs 2,000 per year."])
    p.save()


def wfh_policy(out, scanned_png):
    """2 text pages + 1 scanned page (an image, no text layer)."""
    p = PolicyPDF(out, "HR Policy Manual v3.2 - Work from Home and Conduct", 3)
    p.heading("Work from Home Policy", 18)
    p.para(["Effective from 1 April 2026."])
    p.heading("1. Who can work from home")
    p.para(["Confirmed employees can work from home up to 2 days a week, with their manager's",
            "approval in People Hub. Employees on probation work from the office, unless HR",
            "approves an exception for health reasons."])
    p.heading("2. Core hours")
    p.para(["Core hours are 10:30 am to 4:30 pm IST. Be reachable on chat and phone during core",
            "hours, and keep your calendar up to date."])
    p.heading("3. Equipment and security")
    p.para(["Use only the company laptop for work. Connect through the company VPN. Do not",
            "print client documents at home. Report a lost laptop to IT within 2 hours."])
    p.new_page()
    p.heading("Code of Conduct (summary)", 16)
    p.para(["Treat colleagues and clients with respect. Declare any conflict of interest to HR.",
            "Gifts from clients worth more than Rs 2,000 must be declared and may need to be",
            "returned. Never share client data outside the project team."])
    p.para(["Section 7 (Grievance redressal) is unchanged from the 2019 manual and is attached",
            "as a scanned page on the next page."])
    p.c.showPage()
    # page 3: the scanned image only
    # Read the bytes first so the PDF names the image by its content, not by its folder path:
    # then the file (and its SHA-256) is identical wherever the course folder is unzipped.
    p.c.drawImage(ImageReader(io.BytesIO(open(scanned_png, "rb").read())), 0, 0, width=W, height=H)
    p.c.save()


# ───────────────────────── "scanning" ─────────────────────────
def scan_effect(img, angle=None, noise=14, blur=0.6, seed=0):
    rnd = random.Random(seed)
    angle = angle if angle is not None else rnd.uniform(-3, 3)
    g = img.convert("L")
    g = g.rotate(angle, resample=Image.BICUBIC, expand=False, fillcolor=255)
    g = g.filter(ImageFilter.GaussianBlur(blur))
    px = g.load()
    w, h = g.size
    for _ in range(int(w * h * 0.004)):  # speckles
        x, y = rnd.randrange(w), rnd.randrange(h)
        px[x, y] = rnd.randrange(60, 160)
    # grey paper, lower contrast, uneven light
    g = g.point(lambda v: int(70 + v * 0.62))
    import numpy as np
    a = np.asarray(g).astype(np.float32)
    grad = np.linspace(0, 25, w)[None, :]
    a = np.clip(a - grad + np.random.default_rng(seed).normal(0, noise / 3, a.shape), 0, 255)
    g = Image.fromarray(a.astype("uint8"))
    buf = io.BytesIO()
    g.save(buf, "JPEG", quality=55)
    return Image.open(io.BytesIO(buf.getvalue())).convert("L"), angle


def scanned_grievance_page(path):
    img = Image.new("L", (1240, 1754), 255)  # A4 at 150 dpi
    d = ImageDraw.Draw(img)
    f = lambda s, b=False: ImageFont.truetype(DV + ("DejaVuSerif-Bold.ttf" if b else "DejaVuSerif.ttf"), s)
    d.text((100, 90), "NILAVELI SOFTWORKS - HR MANUAL (2019 EDITION)", font=f(26, True), fill=0)
    d.line((100, 135, 1140, 135), fill=0, width=2)
    d.text((100, 190), "Section 7. Grievance redressal", font=f(34, True), fill=0)
    body = ["7.1 Any employee may raise a grievance about pay, leave,",
            "working conditions or the behaviour of a colleague.",
            "",
            "7.2 Raise it in writing with HR within 7 days of the event.",
            "Use the grievance form or email grievance@nilaveli.example.",
            "",
            "7.3 The Grievance Committee (HR head, one department",
            "head and one elected staff member) replies in writing",
            "within 15 working days.",
            "",
            "7.4 If you are not satisfied, you may appeal to the",
            "Managing Director within 10 working days of the reply.",
            "",
            "7.5 Complaints of sexual harassment go to the Internal",
            "Committee under the POSH Act, not to this committee.",
            "",
            "7.6 No employee will face any action for raising a",
            "grievance in good faith."]
    y = 280
    for ln in body:
        d.text((100, y), ln, font=f(28), fill=0)
        y += 46
    d.text((100, 1650), "Page 41", font=f(22), fill=0)
    s, _ = scan_effect(img, angle=1.6, seed=7)
    s.save(path, quality=72)
    return body


# ───────────────────────── scanned forms ─────────────────────────
PEOPLE = [("Anjali Menon", "NS-1043"), ("Rahul Nair", "NS-1107"), ("Fathima Beevi", "NS-0982"), ("Joseph Thomas", "NS-1215"),
          ("Sreelakshmi K", "NS-1301"), ("Arjun Pillai", "NS-0877"), ("Neethu George", "NS-1188"), ("Mohammed Shafi", "NS-1254"),
          ("Divya Varghese", "NS-1022"), ("Vishnu Prasad", "NS-1330")]
ML = {"name": "പേര്", "id": "ജീവനക്കാരന്റെ നമ്പർ", "type": "അവധിയുടെ തരം", "from": "മുതൽ", "to": "വരെ",
      "days": "ദിവസങ്ങൾ", "reason": "കാരണം", "amount": "തുക", "purpose": "ആവശ്യം", "date": "തീയതി"}


def form_image(kind, vals, malayalam):
    img = Image.new("L", (1240, 1754), 255)
    d = ImageDraw.Draw(img)
    hb = ImageFont.truetype(DV + "DejaVuSans-Bold.ttf", 34)
    lab = ImageFont.truetype(DV + "DejaVuSans.ttf", 26)
    mlf = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSerif.ttf", 26, layout_engine=ImageFont.Layout.RAQM)
    hand = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf", 32) \
        if os.path.exists("/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf") else lab
    title = "LEAVE APPLICATION FORM (HR-07)" if kind == "leave" else "EXPENSE REIMBURSEMENT CLAIM (FN-03)"
    d.text((100, 90), COMPANY, font=lab, fill=0)
    d.text((100, 140), title, font=hb, fill=0)
    d.rectangle((90, 210, 1150, 1500), outline=0, width=3)
    fields = (["name", "id", "type", "from", "to", "days", "reason"] if kind == "leave"
              else ["name", "id", "date", "purpose", "amount"])
    labels = {"name": "Name", "id": "Employee ID", "type": "Leave type", "from": "From date", "to": "To date",
              "days": "Number of days", "reason": "Reason", "date": "Date of expense", "purpose": "Purpose", "amount": "Amount (Rs)"}
    y = 250
    for k in fields:
        d.text((120, y), labels[k], font=lab, fill=0)
        if malayalam:
            d.text((120, y + 34), ML[k], font=mlf, fill=60)
        d.line((470, y + 40, 1120, y + 40), fill=0, width=2)
        d.text((480, y - 2), vals[k], font=hand, fill=20)
        y += 130 if malayalam else 110
    d.text((120, 1420), "Signature: ______________    Manager: ______________", font=lab, fill=0)
    return img


def make_forms(folder):
    truth = []
    types = ["Casual leave", "Sick leave", "Earned leave"]
    for i, (name, eid) in enumerate(PEOPLE):
        kind = "leave" if i < 6 else "claim"
        malayalam = i in (2, 5, 8)
        if kind == "leave":
            day = 3 + i * 2
            n = [1, 2, 3, 1, 5, 2][i]
            vals = {"name": name, "id": eid, "type": types[i % 3], "from": f"{day:02d}/12/2026",
                    "to": f"{day + n - 1:02d}/12/2026", "days": str(n),
                    "reason": ["Family function in Thrissur", "Fever", "Trip to Munnar", "Bank work", "Sister's wedding", "Dental surgery"][i]}
        else:
            vals = {"name": name, "id": eid, "date": f"{10 + i:02d}/11/2026",
                    "purpose": ["Client visit to Infopark", "Taxi to Kochi airport", "Team lunch with client", "Train to Coimbatore"][i - 6],
                    "amount": ["1,240", "1,850", "4,500", "985"][i - 6]}
        img = form_image(kind, vals, malayalam)
        s, ang = scan_effect(img, seed=100 + i, noise=10 + (i % 4) * 4, blur=0.5 + (i % 3) * 0.25)
        fn = f"form_{i + 1:02d}_{kind}.jpg"
        s.save(os.path.join(folder, fn), quality=72)
        truth.append({"file": fn, "kind": kind, "malayalam_labels": malayalam, "angle_deg": round(ang, 2), "values": vals})
    json.dump(truth, open(os.path.join(folder, "forms_truth.json"), "w"), indent=2, ensure_ascii=False)


# ───────────────────────── messy PDFs ─────────────────────────
def messy_two_column(path):
    c = rl_canvas.Canvas(path, pagesize=A4, invariant=1)
    c.setFont("BodyB", 16)
    c.drawString(50, H - 60, "Ernakulam Commuter News - December 2026 (course-made)")
    left = ["Water Metro adds a new route",
            "The water metro now runs a",
            "trial route between two island",
            "jetties every 20 minutes in the",
            "morning rush. Officials say the",
            "trial will last for six weeks.",
            "",
            "Cycle lane on Marine Drive",
            "A 2 km cycle lane opened along",
            "the walkway. Cyclists must use",
            "lights after 7 pm."]
    right = ["Metro feeder buses",
             "Feeder buses now meet every",
             "train at two stations. Tickets",
             "can be paid with the same",
             "travel card used on the metro.",
             "",
             "Monsoon advisory",
             "During heavy rain some ferry",
             "services may be cancelled at",
             "short notice. Check the notice",
             "board at the jetty."]
    c.setFont("Body", 11)
    for i, ln in enumerate(left):
        c.drawString(50, H - 100 - i * 16, ln)
    for i, ln in enumerate(right):
        c.drawString(W / 2 + 15, H - 100 - i * 16, ln)
    c.save()


def messy_headers(path):
    c = rl_canvas.Canvas(path, pagesize=A4, invariant=1)
    text = ["Kerala Spice Board Quarterly Notes (course-made sample)",
            "Cardamom prices were steady this quarter, with the auc-",
            "tion average close to last year's level. Growers in Idukki",
            "reported lower yields because of uneven rain in the mon-",
            "soon months. Pepper exports rose slightly, helped by de-",
            "mand from new buyers in the Middle East.",
            "Turmeric farmers in Wayanad are trying drip irrigation,",
            "which uses less water. Early results look promising, but",
            "the cost of pipes is a concern for small farms."]
    pages = [text[:6], text[6:]]
    for n, chunk in enumerate(pages, 1):
        c.setFont("Body", 9)
        c.drawString(50, H - 40, "SPICE NOTES  |  Q3 2026  |  DRAFT")
        c.drawRightString(W - 50, 40, f"- {n} -")
        c.drawString(50, 40, "Course-made sample. Not real data.")
        c.setFont("Body", 11)
        for i, ln in enumerate(chunk):
            c.drawString(50, H - 90 - i * 16, ln)
        c.showPage()
    c.save()


def messy_table(path):
    c = rl_canvas.Canvas(path, pagesize=A4, invariant=1)
    c.setFont("BodyB", 15)
    c.drawString(50, H - 60, "Houseboat price list - Alappuzha (course-made sample)")
    rows = [["Boat type", "Bedrooms", "Day cruise (Rs)", "Overnight (Rs)"],
            ["Standard", "1", "6,500", "9,000"],
            ["Deluxe", "2", "9,000", "14,500"],
            ["Premium", "3", "13,000", "21,000"],
            ["Luxury", "4", "18,000", "30,000"]]
    y = H - 110
    xs = [50, 190, 290, 430, 560]
    for ri, r in enumerate(rows):
        for ci, cell in enumerate(r):
            c.setFont("BodyB" if ri == 0 else "Body", 11)
            c.drawString(xs[ci] + 5, y + 6, cell)
        y -= 26
    for ri in range(len(rows) + 1):
        c.line(xs[0], H - 110 + 26 - ri * 26, xs[-1], H - 110 + 26 - ri * 26)
    for x in xs:
        c.line(x, H - 110 + 26, x, H - 110 + 26 - 26 * len(rows))
    c.setFont("Body", 10)
    c.drawString(50, y - 20, "Prices include meals. GST extra. Sample figures for the parsing lab only.")
    c.save()


# ───────────────────────── web page ─────────────────────────
WEB = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Kochi - Travel Guide (course copy)</title>
<link rel="canonical" href="https://travel.example.org/wiki/Kochi"></head>
<body>
<div id="cookie-banner">We use cookies to improve your experience. <button>Accept all</button></div>
<header class="site-header"><a href="/">TravelWiki</a>
<nav class="top-nav"><a href="/">Home</a> | <a href="/random">Random page</a> | <a href="/login">Log in</a> | <a href="/donate">Donate</a></nav>
</header>
<aside class="sidebar"><h3>Tools</h3><ul><li><a href="/print">Print</a></li><li><a href="/related">Related pages</a></li></ul>
<div class="ad">ADVERTISEMENT: Cheap flights to Kochi! Book now and save 40%!</div></aside>
<main id="content">
<h1>Kochi</h1>
<p class="lead">Kochi is a port city on the coast of Kerala, spread across the mainland (Ernakulam) and several islands. It is known for Fort Kochi, the backwaters and its long history as a spice-trading port.</p>
<h2>Understand</h2>
<p>The city mixes old trading quarters with a busy modern centre. Malayalam is the main language; English is widely understood in shops and hotels.</p>
<h2>Get in</h2>
<p>Cochin International Airport is about 30 km north of Ernakulam. Ernakulam Junction and Ernakulam Town are the main railway stations.</p>
<div class="ad">Sponsored: Book your airport taxi today!</div>
<h2>Get around</h2>
<p>The Kochi Metro runs through the mainland. Ferries and the water metro connect the islands. Autorickshaws are everywhere; agree the fare or ask for the meter before you start.</p>
<h2>See</h2>
<ul><li><b>Fort Kochi</b> - colonial-era streets, the Chinese fishing nets and art cafés.</li>
<li><b>Mattancherry</b> - the old spice market area and antique shops.</li>
<li><b>Marine Drive</b> - a waterfront walkway, busy at sunset.</li></ul>
<h2>Eat</h2>
<p>Try appam with stew, Kerala fish curry and a banana-leaf sadya. Many restaurants close between 3 pm and 6 pm.</p>
<h2>Stay safe</h2>
<p>During the monsoon (June to September) some ferry services may stop in heavy rain. Carry an umbrella and check notices at the jetty.</p>
<p class="note">Sample text written for the course parsing lab. Check timings and fares on official sources before you travel.</p>
</main>
<footer class="site-footer"><p>Text is available under the Creative Commons Attribution-ShareAlike licence (CC BY-SA 4.0); additional terms may apply.</p>
<p><a href="/privacy">Privacy policy</a> | <a href="/about">About</a> | <a href="/disclaimer">Disclaimers</a></p></footer>
<script>trackVisitor();</script>
</body></html>
"""
WEB2 = """<!DOCTYPE html><html><head><title>Munnar | Hill Stations of Kerala (course copy)</title></head><body>
<div class="topbar"><a href="/">Home</a> <a href="/hotels">Hotels</a> <a href="/deals">Deals</a></div>
<div class="newsletter-popup">Subscribe for 10% off your next booking!</div>
<article><h1>Munnar</h1>
<p>Munnar is a hill town in Idukki district, about 130 km east of Kochi, known for tea estates and cool weather.</p>
<h2>When to go</h2><p>September to March is pleasant. Heavy monsoon rain from June to August can cause landslides on the ghat roads.</p>
<h2>Getting there</h2><p>The nearest railway station is Aluva. Buses and taxis take about 4 hours from Kochi.</p>
<h2>Things to do</h2><ul><li>Walk through a tea estate.</li><li>Visit a tea museum.</li><li>See the Nilgiri tahr in a national park, when it is open.</li></ul>
</article>
<div class="share-buttons">Share on social media</div>
<footer>Content licence: CC BY-SA 4.0. Photos are not included.</footer></body></html>
"""
WEB3 = """<!DOCTYPE html><html><head><title>Alappuzha backwaters - Visitor notes (course copy)</title></head><body>
<nav>Menu: Home | Boats | Contact</nav>
<div id="content"><h1>Alappuzha</h1>
<p>Alappuzha (Alleppey) is about 55 km south of Kochi and is the main starting point for backwater houseboat trips.</p>
<h2>Houseboats</h2><p>Day cruises usually run from late morning to late afternoon. Overnight boats moor at sunset and include meals.</p>
<h2>Responsible travel</h2><p>Choose boats with proper waste disposal and do not throw plastic into the water.</p></div>
<div class="sponsor-box">Sponsored: Luxury houseboats from Rs 9,999!</div>
<footer>All rights reserved. Do not copy without permission.</footer></body></html>
"""
ROBOTS = """# robots.txt for travel.example.org (course copy)
User-agent: *
Disallow: /login
Disallow: /search
Disallow: /api/
Crawl-delay: 5

User-agent: BadBot
Disallow: /
"""


def main():
    hr = mk("hr_policies")
    leave_policy(os.path.join(hr, "HR_Leave_Policy.pdf"))
    travel_policy(os.path.join(hr, "HR_Travel_Reimbursement_Policy.pdf"))
    scan_png = os.path.join(mk("tmp"), "grievance_scan.jpg")
    scanned_grievance_page(scan_png)
    wfh_policy(os.path.join(hr, "HR_WFH_and_Conduct_Policy.pdf"), scan_png)
    make_forms(mk("forms"))
    ms = mk("messy")
    messy_two_column(os.path.join(ms, "messy_1_two_column.pdf"))
    messy_headers(os.path.join(ms, "messy_2_headers_footers.pdf"))
    messy_table(os.path.join(ms, "messy_3_table.pdf"))
    web = mk("web")
    open(os.path.join(web, "kochi_guide.html"), "w").write(WEB)
    open(os.path.join(web, "robots.txt"), "w").write(ROBOTS)
    open(os.path.join(web, "munnar.html"), "w").write(WEB2)
    open(os.path.join(web, "alappuzha.html"), "w").write(WEB3)
    for root, _, files in sorted(os.walk(ROOT)):
        for f in sorted(files):
            p = os.path.join(root, f)
            print(f"{os.path.relpath(p, ROOT):48s} {os.path.getsize(p) // 1024:5d} KB")


if __name__ == "__main__":
    main()
