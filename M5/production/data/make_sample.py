"""Make the course-made sample data for M5.11–M5.15 (no real people, no real enquiries).

Writes:
  data/form_submissions.json  120 website-form enquiries for Malabar Skill Academy on 2 Dec 2026
  data/crm_seed.json          the CRM contacts that already exist: 114 of the 120.
                              6 were missed when the webhook failed during the Instagram-ad rush (20:00-20:15).
Run:  python3 data/make_sample.py
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common.phone import normalise_phone  # noqa: E402

FIRST = ["Anjali", "Arjun", "Fathima", "Rahul", "Sneha", "Muhammed", "Aswathy", "Vishnu", "Nimisha", "Sreejith",
         "Aysha", "Gokul", "Lakshmi", "Nikhil", "Shabna", "Akhil", "Devika", "Faris", "Meera", "Jithin",
         "Riya", "Abhijith", "Haritha", "Sahad", "Keerthana", "Adarsh", "Nandana", "Irfan", "Gopika", "Basil"]
LAST = ["Nair", "Menon", "K", "P", "Varghese", "Thomas", "Rahman", "Pillai", "Kurian", "Babu", "Jose", "Haneef"]
COURSES = ["Data Analytics", "Full-Stack Web", "Digital Marketing", "Tally & GST", "Python Basics"]
MISSED = {"F-2026-1203-0091", "F-2026-1203-0092", "F-2026-1203-0094", "F-2026-1203-0095", "F-2026-1203-0097", "F-2026-1203-0098"}


def fmt_phone(rng, digits):
    style = rng.randint(0, 3)  # the 4 formats the admissions head mentioned in the M5.04 call
    if style == 0:
        return "+91" + digits
    if style == 1:
        return digits[:5] + " " + digits[5:]
    if style == 2:
        return "0" + digits
    return "+91-" + digits[:5] + "-" + digits[5:]


def main():
    rng = random.Random(21)
    subs, used = [], set()
    for i in range(1, 121):
        while True:
            digits = rng.choice("6789") + "".join(rng.choice("0123456789") for _ in range(9))
            if digits not in used:
                used.add(digits)
                break
        first, last = rng.choice(FIRST), rng.choice(LAST)
        # spread through the day, with the ad rush at 20:00-20:15 (submissions 81-100)
        if 81 <= i <= 100:
            hh, mm = 20, (i - 81) * 15 // 20
        else:
            minute = 7 * 60 + (i if i < 81 else i - 20) * 7
            hh, mm = minute // 60, minute % 60
        sid = f"F-2026-1203-{i:04d}"
        subs.append({
            "id": sid,
            "submittedAt": f"2026-12-02T{hh:02d}:{mm:02d}:{(i * 7) % 60:02d}+05:30",
            "name": f"{first} {last}",
            "phone": fmt_phone(rng, digits),
            "email": f"{first.lower()}.{last.lower().replace(' ', '')}{i}@example.in",
            "course": rng.choice(COURSES),
            "language": rng.choice(["en", "ml", "ml", "manglish"]),
        })
    crm = []
    for s in subs:
        if s["id"] in MISSED:
            continue
        crm.append({"phone": normalise_phone(s["phone"]), "email": s["email"], "firstname": s["name"].split()[0],
                    "lastname": s["name"].split(" ", 1)[1], "course_interest": s["course"], "source_id": s["id"]})
    here = os.path.dirname(__file__)
    json.dump(subs, open(os.path.join(here, "form_submissions.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(crm, open(os.path.join(here, "crm_seed.json"), "w"), indent=1, ensure_ascii=False)
    print(f"form submissions: {len(subs)}  ·  CRM contacts: {len(crm)}  ·  missed by the webhook: {len(subs) - len(crm)}")


if __name__ == "__main__":
    main()
