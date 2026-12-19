"""Practical Coding Set 4 · Handling webhook payloads (M5 homework)

Real systems send you messy JSON. Write each function below, then run:
    python3 practical_set4_webhooks.py
Every test prints PASS or FAIL. No AI tools for interview-prep sets.
"""
import json


# P1. Parse a raw webhook body. Return (data, None) for a JSON object, or (None, reason).
#     Reasons: "empty", "not json", "not an object".
def parse_body(raw):
    ...


# P2. Return a list of problems with an enquiry dict (empty list = fine).
#     Problems: "missing name", "missing email", "bad email", "missing message", "message too long" (> 1000 chars).
def problems(enquiry):
    ...


# P3. Normalise an Indian mobile number to "+91XXXXXXXXXX", or return None.
#     Accept spaces, dashes, brackets, a leading 0, 91 or +91. A mobile has 10 digits starting 6-9.
def normalise_mobile(raw):
    ...


# P4. Safely read a nested value: get_path({"a": {"b": 1}}, "a.b") -> 1; missing -> default.
def get_path(data, dotted, default=None):
    ...


# P5. Find duplicates: group enquiries by normalised mobile (or lower-case email if the mobile is bad).
#     Return {key: [ids]} only for keys with 2+ enquiries.
def find_duplicates(enquiries):
    ...


# P6. Keep the FIRST enquiry per person (same key as P5), in the original order.
def dedupe(enquiries):
    ...


# P7. Count enquiries per course, most first; ties in alphabetical order. Return a list of (course, count).
def count_by_course(enquiries):
    ...


# P8. Verify a webhook signature: HMAC-SHA256 of the raw body with the shared secret, hex.
#     Use hmac.compare_digest. Return True or False.
def verify_signature(raw_body: bytes, secret: str, signature_hex: str) -> bool:
    ...


# ---------------- tests (do not change) ----------------
def _tests():
    import hmac, hashlib
    E = [
        {"id": 1, "name": "Anu", "email": "anu@example.in", "phone": "98470 12345", "course": "Data Analytics", "message": "hi"},
        {"id": 2, "name": "Midhun", "email": "midhun@example.in", "phone": "+91-94470-12345", "course": "Full Stack", "message": "fees?"},
        {"id": 3, "name": "Anu J", "email": "ANU@example.in", "phone": "098470 12345", "course": "Data Analytics", "message": "again"},
        {"id": 4, "name": "Sara", "email": "sara@example.in", "phone": "12345", "course": "AI Engineer", "message": "x"},
        {"id": 5, "name": "Sara A", "email": "Sara@Example.in", "phone": "", "course": "AI Engineer", "message": "y"},
    ]
    sig = hmac.new(b"s3cret", b'{"a":1}', hashlib.sha256).hexdigest()
    checks = [
        ("P1 object", lambda: parse_body('{"a": 1}'), ({"a": 1}, None)),
        ("P1 empty", lambda: parse_body("  "), (None, "empty")),
        ("P1 not json", lambda: parse_body("{name: Anu}"), (None, "not json")),
        ("P1 list", lambda: parse_body("[1, 2]"), (None, "not an object")),
        ("P2 ok", lambda: problems(E[0]), []),
        ("P2 many", lambda: problems({"name": "", "email": "x@y", "message": ""}), ["missing name", "bad email", "missing message"]),
        ("P2 long", lambda: problems({"name": "A", "email": "a@b.in", "message": "z" * 1001}), ["message too long"]),
        ("P3 spaces", lambda: normalise_mobile("98470 12345"), "+919847012345"),
        ("P3 +91 dashes", lambda: normalise_mobile("+91-94470-12345"), "+919447012345"),
        ("P3 leading 0", lambda: normalise_mobile("(0) 98950 12345"), "+919895012345"),
        ("P3 landline", lambda: normalise_mobile("0484 2345678"), None),
        ("P3 short", lambda: normalise_mobile("12345"), None),
        ("P4 nested", lambda: get_path({"body": {"contact": {"email": "a@b.in"}}}, "body.contact.email"), "a@b.in"),
        ("P4 missing", lambda: get_path({"body": {}}, "body.contact.email", "none"), "none"),
        ("P5 dupes", lambda: find_duplicates(E), {"+919847012345": [1, 3], "sara@example.in": [4, 5]}),
        ("P6 dedupe", lambda: [e["id"] for e in dedupe(E)], [1, 2, 4]),
        ("P7 counts", lambda: count_by_course(E), [("AI Engineer", 2), ("Data Analytics", 2), ("Full Stack", 1)]),
        ("P8 good", lambda: verify_signature(b'{"a":1}', "s3cret", sig), True),
        ("P8 tampered", lambda: verify_signature(b'{"a":2}', "s3cret", sig), False),
    ]
    ok = 0
    for name, fn, want in checks:
        try:
            got = fn()
        except Exception as e:  # unfinished functions return None or crash
            got = f"error: {e}"
        good = got == want
        ok += good
        print(f"{'PASS' if good else 'FAIL'}  {name}" + ("" if good else f"   got {got!r}, want {want!r}"))
    print(f"\n{ok}/{len(checks)} passed")


if __name__ == "__main__":
    _tests()
