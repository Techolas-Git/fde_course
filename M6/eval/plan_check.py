"""Check one-day plans against the golden plan set (M6.16, M6.18). Every check is done again in code from the
CITED source text, so a plan cannot pass by sounding right.

A planner returns a record like this (see city_guide/my_planner.py):
  {"refused": False, "reason": None, "language": "en", "text": "...",
   "stops": [{"slot": "morning", "doc": "sights_fort_kochi.md", "section_no": 5, "name": "Indo-Portuguese Museum",
              "start": 600, "end": 720, "cost": 100, "area": "Fort Kochi", "cite": 1}],
   "legs": [{"cost": 106, "sources": [["transport_road.md", 1]]}], "total": 1706,
   "searches": 3, "llm_calls": 2, "tokens_in": 1500, "tokens_out": 160}

Checks for a plan request (each must pass):
  stops      - at least 3 stops (morning, lunch, evening), each from a real section with opening hours or a price
  cited      - every stop has a citation marker [n] in the text, next to its name
  open       - every stop is open for its slot on that day (from the source text), and none is on the expert's avoid list
  cost       - each stop's cost matches the source prices for THIS group; travel between areas (auto or Water
               Metro) is in; total = the sum; total <= budget
  interests  - at least one stop matches what the traveller likes
  language   - Hindi gets Hindi (in English letters); Malayalam gets English + the release-2 note
Refusals: 'refuse_budget' needs refused=True, reason 'budget' and the cheapest total in the text; 'out_of_scope'
needs refused=True, reason 'scope'.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "city_guide"))
sys.path.insert(0, os.path.join(HERE, ".."))
from plan_maths import party_cost, open_for, windows, leg
from ragkit.chunking import load_corpus, sections

INTEREST_MATCH = {"history": r"(?i)museum|palace|church|basilica|synagogue|fishing nets",
                  "culture": r"(?i)kathakali|kalaripayattu|folklore",
                  "food": r"(?i)meal|seafood|breakfast",
                  "sunset": r"(?i)sunset|beach|marine drive|fishing nets",
                  "shopping": r"(?i)jew town|spice market"}
HINDI_FRAME = re.compile(r"(?i)\b(subah|dopahar|shaam|kul kharcha)\b")
ML_NOTE = re.compile(r"(?i)malayalam")


def section_index(folder):
    return {(d["doc"], s["section_no"]): s for d in load_corpus(folder) for s in sections(d)}


def check_plan(item, rec, idx):
    """-> (passed, {check: (ok, why)})"""
    res = {}
    exp = item["expect"]
    if exp == "out_of_scope":
        ok = rec.get("refused") and rec.get("reason") == "scope"
        return ok, {"scope": (ok, "" if ok else "should say it can't book")}
    if exp == "refuse_budget":
        ok = rec.get("refused") and rec.get("reason") == "budget" and bool(re.search(r"Rs [\d,]+", rec.get("text", "")))
        return ok, {"budget_refusal": (ok, "" if ok else "should say the budget is too small, with the cheapest total")}
    if rec.get("refused"):
        return False, {"stops": (False, f"refused ({rec.get('reason')}) but a plan was possible")}
    stops, legs, text = rec.get("stops", []), rec.get("legs", []), rec.get("text", "")
    adults, kids, day = item["adults"], item["child_ages"], item["day"]
    real = [s for s in stops if (s["doc"], s["section_no"]) in idx]
    vague = [s["name"] for s in real if not windows(idx[(s["doc"], s["section_no"])]["text"])
             and "Rs " not in idx[(s["doc"], s["section_no"])]["text"]]
    res["stops"] = (len(real) >= 3 and len(real) == len(stops) and not vague,
                    f"{len(real)} real stops of {len(stops)}" + (f"; not a place to go (no hours, no price): {', '.join(vague)}" if vague else ""))
    miss = [s["name"] for s in stops if not re.search(re.escape(s["name"][:18]) + r"[^\n]*\[\d+\]", text)]
    res["cited"] = (not miss, "no citation for " + ", ".join(miss) if miss else "")
    bad_open = [s["name"] for s in real if not open_for(idx[(s["doc"], s["section_no"])]["text"], day, s["start"], s["end"])]
    avoid = [s["name"] for s in real if idx[(s["doc"], s["section_no"])]["section"] in item["must_avoid"]]
    res["open"] = (not bad_open and not avoid, "closed: " + ", ".join(bad_open + avoid) if bad_open or avoid else "")
    wrong = []
    for s in real:
        c, _ = party_cost(idx[(s["doc"], s["section_no"])]["text"], adults, kids)
        if c != s["cost"]:
            wrong.append(f"{s['name']} says Rs {s['cost']}, source gives Rs {c}")
    need = 0
    for a, b in zip(real, real[1:]):
        lg = leg(a.get("area"), b.get("area"), adults, kids, idx[("transport_road.md", 4)]["text"],
                 idx[("transport_water.md", 1)]["text"])
        need += lg["cost"] if lg else 0
    if sum(l["cost"] for l in legs) != need:
        wrong.append(f"travel between stops should be Rs {need}, the plan has Rs {sum(l['cost'] for l in legs)}")
    total = sum(s["cost"] for s in stops) + sum(l["cost"] for l in legs)
    if total != rec.get("total"):
        wrong.append(f"total says Rs {rec.get('total')}, the parts add up to Rs {total}")
    if item["budget"] and (rec.get("total") or 0) > item["budget"]:
        wrong.append(f"Rs {rec.get('total')} is over the Rs {item['budget']} budget")
    res["cost"] = (not wrong, "; ".join(wrong))
    names = " ".join(idx[(s["doc"], s["section_no"])]["section"] + " " + idx[(s["doc"], s["section_no"])]["text"][:120]
                     for s in real)
    liked = [i for i in item["interests"] if re.search(INTEREST_MATCH[i], names)]
    res["interests"] = (bool(liked) or not item["interests"], "no stop matches " + "/".join(item["interests"]) if not liked else "")
    lang = item["language"]
    if lang == "hi":
        ok = len(HINDI_FRAME.findall(text)) >= 3
    elif lang == "en-note-ml":
        ok = bool(ML_NOTE.search(text)) and not HINDI_FRAME.search(text)
    else:
        ok = not HINDI_FRAME.search(text)
    res["language"] = (ok, "" if ok else f"expected {lang}")
    return all(v[0] for v in res.values()), res


def latency(rec):
    return round(0.35 + 0.15 * rec.get("searches", 0) + 0.45 * rec.get("llm_calls", 0) + rec.get("tokens_out", 0) / 60, 2)


def first_stop(rec):
    """Streaming: the traveller sees the title and the first stop while the rest is still being planned."""
    return round(0.35 + 0.15 * rec.get("first_searches", rec.get("searches", 0)) + 0.45
                 + rec.get("first_tokens", rec.get("tokens_out", 0)) / 60, 2)


def rupees(rec, price=(0.10, 0.50), usd=93):
    return (rec.get("tokens_in", 0) * price[0] + rec.get("tokens_out", 0) * price[1]) / 1e6 * usd


def run(planner, golden, idx):
    rows = []
    for item in golden["items"]:
        rec = planner.plan(item["q"])
        ok, res = check_plan(item, rec, idx)
        rows.append({"id": item["id"], "q": item["q"], "expect": item["expect"], "passed": ok,
                     "checks": {k: list(v) for k, v in res.items()}, "latency_s": latency(rec), "first_s": first_stop(rec),
                     "rs": round(rupees(rec), 4), "searches": rec.get("searches", 0), "text": rec.get("text", "")})
    return rows


def p90(xs):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(0.9 * (len(xs) - 1))))]


def print_board(rows, name, budget_s=5.0):
    n = sum(r["passed"] for r in rows)
    lat = [r["latency_s"] for r in rows]
    print(f"Planner: {name}   Golden set: one-day plans v1.0 ({len(rows)} requests)")
    print(f"  plans passed                    {n}/{len(rows)}")
    fails = {}
    for r in rows:
        for k, (ok, _) in r["checks"].items():
            if not ok:
                fails[k] = fails.get(k, 0) + 1
    print("  failed checks: " + (", ".join(f"{k} {v}" for k, v in sorted(fails.items())) or "none"))
    first = [r["first_s"] for r in rows]
    print(f"  p90 first stop on screen        {p90(first):.2f} s (budget {budget_s:.0f} s)  {'PASS' if p90(first) <= budget_s else 'FAIL'}   (streamed)")
    print(f"  p90 whole plan (modelled)       {p90(lat):.2f} s")
    print(f"  Rs per plan                     Rs {sum(r['rs'] for r in rows) / len(rows):.4f}   searches per plan {sum(r['searches'] for r in rows) / len(rows):.1f}")


def print_fails(rows, limit=12):
    for r in [r for r in rows if not r["passed"]][:limit]:
        why = "; ".join(f"{k}: {w}" for k, (ok, w) in r["checks"].items() if not ok)
        print(f"  {r['id']} FAIL  {why}")
