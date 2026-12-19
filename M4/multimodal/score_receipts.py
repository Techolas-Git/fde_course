"""Score extracted receipts against the answers we know (expected.jsonl).

6 fields per receipt: merchant, date, total, gst, payment_mode, number of items.
    python3 multimodal/score_receipts.py            (reads multimodal/extracted.json)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ["merchant", "date", "total", "gst", "payment_mode", "items"]


def same(field, got, want):
    if field == "merchant":
        return want.split(",")[0].lower() in (got or "").lower()      # "Kayal Mart" is enough
    if field in ("total", "gst"):
        want = want or None                                         # 0 GST on the receipt = no GST line
        return (got is None and want is None) or (got is not None and want is not None and abs(float(got) - float(want)) < 0.5)
    if field == "items":
        return len(got or []) == len(want)
    return got == want


def main():
    exp = {e["file"]: e for e in map(json.loads, open(os.path.join(HERE, "receipts", "expected.jsonl"), encoding="utf-8"))}
    got = json.load(open(os.path.join(HERE, "extracted.json"), encoding="utf-8"))
    right = all_ok = 0
    for f, e in exp.items():
        g = got.get(f, {})
        wrong = [k for k in FIELDS if not same(k, g.get(k), e[k])]
        right += len(FIELDS) - len(wrong)
        all_ok += not wrong
        print(f"{f}  {e['style']:<11} {len(FIELDS) - len(wrong)}/6  " + (("wrong: " + ", ".join(wrong)) if wrong else "all correct"))
    n = len(exp) * len(FIELDS)
    print(f"\nfields correct: {right}/{n} ({right / n:.0%})   receipts fully correct: {all_ok}/{len(exp)}")


if __name__ == "__main__":
    main()
