"""M8.15 demo: find and mask Indian personal data, why the Aadhaar checksum matters, and what the traces keep.

    python3 pii/demo.py
All numbers below are made up for the course. The Aadhaar-shaped ones pass the Verhoeff checksum so the demo
works, but they are not anyone's Aadhaar (UIDAI never issues numbers starting with 0 or 1; these were generated).
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["HR_APP_NO_AUTOLOAD"] = "1"
from pii.redact import find, redact, verhoeff_digit, verhoeff_ok  # noqa: E402
from tracing.tracer import mask  # noqa: E402

print("== 1. What the assistant receives (course-made questions)")
QS = ["My name is Arjun Nair. My Aadhaar is 2345 6789 0124, can HR update my address?",
      "PAN ABCPN1234D and account no 123456789012 at IFSC SBIN0070123 for my salary",
      "Send the reimbursement to arjun@okaxis or call me on +91 98470 12345",
      "Order 123456789012 is my laptop request number, not an Aadhaar",
      "How many casual leave days do I get in a year?"]
for q in QS:
    print(f"  in : {q}\n  out: {redact(q)}")
    print(f"       found {[label for label, _ in find(q)] or 'nothing'}")

print("\n== 2. Why the checksum: a 12-digit number is not always an Aadhaar")
base = "23456789012"
good = base + str(verhoeff_digit(base))
bad = base + str((int(good[-1]) + 1) % 10)
print(f"  {good}: Verhoeff {'ok' if verhoeff_ok(good) else 'fails'} -> masked as Aadhaar")
print(f"  {bad}: Verhoeff {'ok' if verhoeff_ok(bad) else 'fails'} -> left alone by the Aadhaar rule (an order number?)")
print("  The trace masker still blanks every 12-digit number as a backstop: traces are not the place to guess.")
print("  " + mask(f"order {bad}"))

print("\n== 3. What reaches the traces (tracing/tracer.py mask = pii.redact + the M8.12 backstop)")
print("  " + mask(QS[0]))

print("\n== 4. DPDP Act 2023 and Rules 2025: what applies when (checked 17 Dec 2026; not legal advice)")
for when, what in [("13/14 Nov 2025", "Rules notified; the Data Protection Board and the definitions start at once"),
                   ("about Nov 2026", "consent managers can register (Rule 4)"),
                   ("about 13 May 2027", "the main duties start: notice, consent, security safeguards (logs kept 1 year),"
                                         " breach notice (Board and people without delay; report in 72 h), erasure"
                                         " (48 h warning), children's data, data principals' rights"),
                   ("until then", "the IT Act's SPDI Rules 2011 still apply to sensitive personal data")]:
    print(f"  {when:<18} {what}")
print("  For our assistant: the client is the data fiduciary; we are its data processor, working under a contract.")
