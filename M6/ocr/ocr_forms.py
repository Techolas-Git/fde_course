"""M6.03 lab: OCR 10 scanned forms three ways and measure the errors against the truth.
   raw       - the scan as it is
   straight  - only straightened (deskewed)
   cleaned   - straightened + even lighting + black-and-white + form lines removed + speckles removed

Run:  python3 ocr/ocr_forms.py [--lang eng|eng+mal]
"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ragkit import ocr

ap = argparse.ArgumentParser()
ap.add_argument("--lang", default="eng")
args = ap.parse_args()

truth = json.load(open("data/forms/forms_truth.json"))
ways = ["raw", "straight", "cleaned"]
tot = {k: [0, 0, 0.0] for k in ways}                    # exact fields, fields, confidence sum
low = []                                                # (confidence, word) of low-confidence words after clean-up
print(f"{'form':20s} {'skew':>5s} {'found':>5s} | {'raw':>7s} {'straight':>9s} {'cleaned':>8s} | conf raw/clean")
t0 = time.perf_counter()
for f in truth:
    gray = ocr.load_gray("data/forms/" + f["file"])
    bw, angle = ocr.cleanup(gray)
    imgs = {"raw": gray, "straight": ocr.rotate(gray, angle), "cleaned": bw}
    row, confs = [], []
    for k in ways:
        text, conf, words = ocr.ocr(imgs[k], lang=args.lang)
        exact = sum(ocr.best_match(v, text) >= 0.999 for v in f["values"].values())
        n = len(f["values"])
        tot[k][0] += exact; tot[k][1] += n; tot[k][2] += conf
        row.append(f"{exact}/{n}")
        confs.append(conf)
        if k == "cleaned":
            low += [(c, w, f["file"]) for w, c in words if c < 60]
    print(f"{f['file']:20s} {f['angle_deg']:5.1f} {-angle:5.1f} | {row[0]:>7s} {row[1]:>9s} {row[2]:>8s} | {confs[0]:3.0f} / {confs[2]:3.0f}")
print()
for k in ways:
    e, t, c = tot[k]
    print(f"{k:9s} {e}/{t} field values read exactly ({e / t:.0%}), mean confidence {c / len(truth):.0f}")
print(f"\nwords under 60% confidence after clean-up: {len(low)}; lowest 5:")
for c, w, fn in sorted(low)[:5]:
    print(f"   {c:4.0f}  {w!r:18s} {fn}")
print(f"time for 30 OCR runs: {time.perf_counter() - t0:.1f}s")
