"""Smoke test for your live link: is the API up, does /predict answer, and how fast?

A smoke test is a quick "does it switch on?" check, not a full test suite.
Free hosting tiers put your app to sleep after ~15 minutes with no visitors; the first request
then waits while it wakes up (a "cold start"). This script waits for that, then times a warm request.

Usage:  python tools/smoke_test.py https://your-app.onrender.com  [sample.json]  [bad_field]
  sample.json  one good input for YOUR /predict (default: a Kochi house). Used-car example:
               python tools/smoke_test.py http://127.0.0.1:8000 examples/sample_input_car.json
  bad_field    the field set to -5 for the "bad input" check. If you leave it out, the script
               uses area_sqft or km_driven when your sample has one, otherwise its first number field.
Only the Python standard library is used, so it runs anywhere.
"""
import json
import sys
import time
import urllib.error
import urllib.request

SAMPLE = {"locality": "Kakkanad", "area_sqft": 1250, "bedrooms": 3, "bathrooms": 2,
          "age_years": 4, "distance_to_city_km": 11.5, "furnishing": "Semi-furnished"}


def call(url, body=None, timeout=90):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if body is not None else "GET",
                                 headers={"Content-Type": "application/json"})
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode()), time.perf_counter() - t0
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or "{}"), time.perf_counter() - t0
    except (urllib.error.URLError, TimeoutError) as e:
        return None, {"error": str(e)}, time.perf_counter() - t0


def pick_bad_field(sample):
    for f in ("area_sqft", "km_driven"):
        if f in sample:
            return f
    nums = [k for k, v in sample.items() if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if not nums:
        sys.exit("your sample has no number field; pass the field to break as the 3rd argument")
    return nums[0]


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python tools/smoke_test.py <base-url> [sample.json] [bad_field]")
    base = sys.argv[1].rstrip("/")
    sample = json.load(open(sys.argv[2], encoding="utf-8")) if len(sys.argv) > 2 else SAMPLE
    bad_field = sys.argv[3] if len(sys.argv) > 3 else pick_bad_field(sample)
    results = []

    code, body, secs = call(base + "/health")
    ok = code == 200
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  GET  /health           {code}  {secs:5.2f}s  {body}")
    if secs > 10:
        print("      ↳ slow first answer: a cold start. Open the link 5 minutes before you demo.")

    code, body, secs = call(base + "/predict", sample)
    ok = code == 200 and isinstance(body.get("price_lakh"), (int, float)) and body["price_lakh"] > 0
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  POST /predict (good)    {code}  {secs:5.2f}s  {body.get('price_text', body)}")

    code, body, secs = call(base + "/predict", {**sample, bad_field: -5})
    ok = code == 422
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  POST /predict (bad)     {code}  {secs:5.2f}s  refused, as it should be" if ok
          else f"FAIL  POST /predict (bad)     {code}  expected 422 for {bad_field} = -5 (add a limit to that field)")

    times = [call(base + "/predict", sample)[2] for _ in range(3)]
    ok = max(times) < 2
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  warm speed (3 calls)    slowest {max(times):.2f}s  (target under 2 s)")

    print(f"\n{sum(results)}/{len(results)} checks passed" + ("  →  ready for demo day" if all(results) else "  →  fix the FAILs"))
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
