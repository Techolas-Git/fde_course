"""Make the synthetic data for take-home briefs A and B (seeded, so every batch gets the same files).
    python3 takehome/make_data.py
Trainers add --truth DIR to write the answer files (never into a learner's folder). All companies, people and numbers are made up."""
import csv
import json
import random
from pathlib import Path

HERE = Path(__file__).parent


def brief_a():
    rnd = random.Random(7)
    d = HERE / "brief_A" / "data"
    (d / "invoices").mkdir(parents=True, exist_ok=True)
    suppliers = [("SUP01", "Ambalakara Cement Depot", "30 days"), ("SUP02", "Kolady Steel Traders", "15 days"),
                 ("SUP03", "Puthenpura Paints", "30 days"), ("SUP04", "Mattupetty Tiles", "45 days")]
    with open(d / "suppliers.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "name", "terms"]); w.writerows(suppliers)
    items = {"Ambalakara Cement Depot": [("OPC cement 50 kg bag", 410), ("PPC cement 50 kg bag", 385)],
             "Kolady Steel Traders": [("TMT bar 12 mm (per kg)", 68), ("Binding wire (per kg)", 92)],
             "Puthenpura Paints": [("Exterior emulsion 20 L", 6850), ("Primer 20 L", 3200)],
             "Mattupetty Tiles": [("Vitrified tile 2x2 (box)", 940), ("Tile adhesive 20 kg", 520)],
             "Valiyathura Glass House": [("Toughened glass 8 mm (sq ft)", 145)]}
    plan = [  # (file, supplier, inv_no, date, due, fmt, special)
        ("inv01.txt", "Ambalakara Cement Depot", "ACD-2201", "2027-01-05", "2027-02-04", 1, ""),
        ("inv02.txt", "Kolady Steel Traders", "KST/8841", "2027-01-20", "2027-02-04", 2, ""),
        ("inv03.txt", "Puthenpura Paints", "PP-0457", "2027-01-28", "2027-02-27", 1, ""),
        ("inv04.txt", "Mattupetty Tiles", "MT 3310", "2027-01-10", "2027-02-24", 2, ""),
        ("inv05.txt", "Ambalakara Cement Depot", "ACD-2214", "2027-02-01", "2027-03-03", 1, ""),
        ("inv06.txt", "Kolady Steel Traders", "KST/8841", "2027-01-20", "2027-02-04", 1, "duplicate"),
        ("inv07.txt", "Puthenpura Paints", "PP-0470", "2027-02-06", "2027-03-08", 2, "total_mismatch"),
        ("inv08.txt", "Valiyathura Glass House", "VGH-12", "2027-02-03", "2027-03-05", 1, "unknown_supplier"),
        ("inv09.txt", "Mattupetty Tiles", "MT 3342", "2027-02-10", "2027-03-27", 3, "messy"),
        ("inv10.txt", "Ambalakara Cement Depot", "ACD-2190", "2026-12-20", "2027-01-19", 2, ""),
        ("inv11.txt", "Kolady Steel Traders", "KST/8903", "2027-02-12", "2027-02-27", 3, "messy"),
        ("inv12.txt", "Puthenpura Paints", "PP-0481", "2027-02-14", "2027-03-16", 1, ""),
    ]
    truth = []
    for fn, sup, no, date, due, fmt, special in plan:
        lines = []
        for desc, rate in rnd.sample(items[sup], k=len(items[sup])):
            qty = rnd.randint(4, 60) if rate < 1000 else rnd.randint(2, 8)
            lines.append((desc, qty, rate, qty * rate))
        sub = sum(l[3] for l in lines)
        gst = round(sub * 0.18)
        total = sub + gst + (500 if special == "total_mismatch" else 0)
        if fmt == 1:
            txt = [f"TAX INVOICE", f"Supplier: {sup}", f"Invoice No: {no}", f"Invoice Date: {date}", f"Due Date: {due}", "Bill to: Pachakili Supplies, Kochi", "",
                   "Description | Qty | Rate | Amount"] + [f"{a} | {b} | {c} | {e}" for a, b, c, e in lines] + ["", f"Subtotal: {sub}", f"GST 18%: {gst}", f"Total: {total}"]
        elif fmt == 2:
            y, m, dd = date.split("-"); y2, m2, d2 = due.split("-")
            txt = [f"{sup.upper()}", f"Invoice #{no}    Dated {dd}/{m}/{y}", f"Payment due by {d2}/{m2}/{y2}", "To: Pachakili Supplies", ""] + \
                  [f"- {a}: {b} x Rs {c:,} = Rs {e:,}" for a, b, c, e in lines] + ["", f"Sub-total Rs {sub:,}", f"CGST 9% Rs {gst // 2:,}  SGST 9% Rs {gst - gst // 2:,}", f"Grand total Rs {total:,}"]
        else:
            y, m, dd = date.split("-"); y2, m2, d2 = due.split("-")
            txt = [f"from {sup.lower()}", f"inv no. {no.lower()} dt {dd}.{m}.{y}", f"pls pay before {d2}.{m2}.{y2}", ""] + \
                  [f"{a.lower()} - {b} nos @ {c} = {e}" for a, b, c, e in lines] + [f"total before tax {sub}", f"tax {gst}", f"amount payable rs.{total:,}/-"]
        (d / "invoices" / fn).write_text("\n".join(txt) + "\n")
        truth.append({"file": fn, "supplier": sup, "invoice_no": no, "date": date, "due_date": due, "subtotal": sub, "gst": gst, "total": total, "items": len(lines), "special": special})
    return truth


def brief_b():
    rnd = random.Random(11)
    d = HERE / "brief_B" / "data"
    (d / "enquiries").mkdir(parents=True, exist_ok=True)
    homes = [{"id": "H1", "name": "Puzhayoram Cottage", "capacity": 4, "rate": 3500}, {"id": "H2", "name": "Thengin Thoppu Villa", "capacity": 8, "rate": 7200},
             {"id": "H3", "name": "Kuttanad Kettu Home", "capacity": 2, "rate": 2400}]
    bookings = [{"home": "H1", "check_in": "2027-03-05", "check_out": "2027-03-08"}, {"home": "H2", "check_in": "2027-03-12", "check_out": "2027-03-15"},
                {"home": "H3", "check_in": "2027-03-01", "check_out": "2027-03-04"}]
    (d / "homes.json").write_text(json.dumps(homes, indent=1))
    (d / "bookings.json").write_text(json.dumps(bookings, indent=1))
    plan = [  # id, name, guests, in, out, home, style, expected issue
        ("E01", "Meera", 3, "2027-03-20", "2027-03-22", "H1", 1, ""),
        ("E02", "Rahul", 6, "2027-03-12", "2027-03-14", "H2", 2, "unavailable"),
        ("E03", "Fathima", 5, "2027-03-25", "2027-03-27", "H1", 1, "over_capacity"),
        ("E04", "Joseph", 2, None, None, "H3", 2, "missing_dates"),
        ("E05", "Lakshmi", 2, "2027-02-01", "2027-02-03", "H3", 1, "past_dates"),
        ("E06", "Arun", 7, "2027-04-02", "2027-04-05", None, 3, ""),
        ("E07", "Sneha", 2, "2027-03-02", "2027-03-03", "H3", 3, "unavailable"),
        ("E08", "Varghese", 4, "2027-03-06", "2027-03-07", "H1", 2, "unavailable"),
        ("E09", "Nisha", 2, "2027-03-18", "2027-03-21", "H3", 1, ""),
        ("E10", "Imran", 10, "2027-04-10", "2027-04-12", None, 2, "over_capacity"),
    ]
    truth = []
    for eid, name, g, ci, co, home, style, issue in plan:
        hn = next((h["name"] for h in homes if h["id"] == home), None)
        def dm(s):
            y, m, dd = s.split("-"); return f"{int(dd)}/{int(m)}/{y}"
        if style == 1:
            txt = f"Subject: Booking enquiry\nFrom: {name}\n\nHi, we are {g} people and would like to stay at {hn} from {ci} to {co}. Is it free? Thanks, {name}"
        elif style == 2:
            when = f"check in {dm(ci)}, check out {dm(co)}" if ci else "sometime next month, dates not fixed yet"
            where = f"the {hn}" if hn else "any of your homes"
            txt = f"Subject: Stay\nFrom: {name}\n\nHello! Family of {g}. Looking at {where}, {when}. Please share the price. - {name}"
        else:
            where = f"{hn}" if hn else "whichever home fits us"
            txt = f"Subject: enquiry\nFrom: {name}\n\nhi pls tell availability for {g} pax, {where}, arriving {dm(ci)} leaving {dm(co)}. regards {name}"
        (d / "enquiries" / f"{eid}.txt").write_text(txt + "\n")
        truth.append({"id": eid, "name": name, "guests": g, "check_in": ci, "check_out": co, "home": home, "issue": issue})
    return truth


if __name__ == "__main__":
    import sys
    ta, tb = brief_a(), brief_b()
    print(f"brief A: {len(ta)} invoices · brief B: {len(tb)} enquiries")
    if "--truth" in sys.argv:   # trainers only: python3 takehome/make_data.py --truth DIR
        out = Path(sys.argv[sys.argv.index("--truth") + 1]); out.mkdir(parents=True, exist_ok=True)
        (out / "truth_A.json").write_text(json.dumps(ta, indent=1))
        (out / "truth_B.json").write_text(json.dumps(tb, indent=1))
        print(f"answer files written to {out}")
