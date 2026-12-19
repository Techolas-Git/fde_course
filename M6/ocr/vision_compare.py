"""M6.03: Tesseract vs a vision LLM on the same forms - cost in rupees, and how to measure accuracy.

Cost part runs anywhere. The accuracy part needs a vision-capable model on the course key:
  python3 ocr/vision_compare.py --run      (set LLM_URL, LLM_KEY, LLM_MODEL; see Setup Guide)

Example prices (check the provider's current price list before quoting a client):
  a mid-size vision model at US$3 per 1M input tokens and US$15 per 1M output tokens; Rs 93 per US$ (course rate, 15 Dec 2026).
  Image tokens: about (width x height) / 750 for Claude-family models; other providers differ.
"""
import argparse, base64, json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ragkit import ocr

USD_INR, IN_PRICE, OUT_PRICE = 93, 3.0, 15.0
PROMPT = ("Read this scanned form. Return JSON only, with these keys if present: name, id, type, from, to, days, "
          "reason, date, purpose, amount. Copy values exactly as written. Use null for anything you cannot read.")


def image_tokens(w, h, long_side=1000):
    s = min(1.0, long_side / max(w, h))            # shrink big scans first: same accuracy, fewer tokens
    return int((w * s) * (h * s) / 750)


def cost_per_form(w=1240, h=1754, out_tokens=150, prompt_tokens=60):
    t = image_tokens(w, h) + prompt_tokens
    return (t * IN_PRICE + out_tokens * OUT_PRICE) / 1e6 * USD_INR, t


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true")
    a = ap.parse_args()
    inr, toks = cost_per_form()
    full = int(1240 * 1754 / 750)
    print(f"one A4 scan at 150 dpi: {full:,} image tokens as is, {toks:,} after shrinking to 1000 px")
    print(f"vision LLM: about Rs {inr:.2f} per form -> Rs {inr * 10_000:,.0f} for 10,000 forms a month")
    t0 = time.perf_counter()
    g = ocr.load_gray("data/forms/form_01_leave.jpg")
    bw, _ = ocr.cleanup(g)
    ocr.ocr(bw)
    print(f"Tesseract: Rs 0 per form (runs on your own CPU), {time.perf_counter() - t0:.1f} s per form here")
    if a.run:
        from ragkit.answer import call_llm  # same env vars; the provider must accept image input
        import requests
        truth = json.load(open("data/forms/forms_truth.json"))[:5]
        for f in truth:
            b64 = base64.b64encode(open("data/forms/" + f["file"], "rb").read()).decode()
            r = requests.post(os.environ["LLM_URL"], timeout=90, headers={"Authorization": f"Bearer {os.environ['LLM_KEY']}"},
                              json={"model": os.environ["LLM_MODEL"], "temperature": 0, "messages": [{"role": "user", "content": [
                                  {"type": "text", "text": PROMPT},
                                  {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}]}]})
            got = json.loads(r.json()["choices"][0]["message"]["content"].strip().strip("`").removeprefix("json"))
            exact = sum(str(got.get(k, "")).strip() == v for k, v in f["values"].items())
            print(f"{f['file']}: {exact}/{len(f['values'])} fields exact")
