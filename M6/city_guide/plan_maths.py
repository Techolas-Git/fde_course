"""Budget and timing maths for the day planner (M6.16) - in CODE, never in the LLM.

Everything here reads the facts from the text of a cited chunk, so every number in a plan can be traced to a source:

  party_cost(text, adults=2, child_ages=[8])  -> (rupees, "2 x Rs 40 + 1 x Rs 20")  or (None, why) if no price
  windows(text)        -> [(570, 780), (840, 990)]   opening windows in minutes after midnight (9:30 am = 570)
  closed_on(text)      -> {"friday": "all day", "sunday": "morning"}
  open_for(text, day, start, end) -> True / False   is it open for that whole slot on that day?
  auto_fare(km)        -> the meter fare in rupees (Rs 30 for the first 1.5 km, Rs 15 per km after that)

Where the source gives a range ("Rs 120 to 200") we use the UPPER price, so a plan never promises less than it costs.
"""
import math, re

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
_NUM = r"([\d,]+)"
_T = r"(\d{1,2}(?::\d\d)?)"


def _n(x):
    return int(x.replace(",", ""))


def _upper(a, b):
    return _n(b) if b else _n(a)


def prices(text):
    """The prices in a chunk: {'adult', 'child', 'child_ages', 'free_under', 'basis'}; adult None if no price."""
    t = " ".join(text.split())
    p = {"adult": None, "child": None, "child_ages": (5, 12), "free_under": 0, "basis": "per person"}
    m = re.search(rf"Rs {_NUM}(?: to {_NUM})? (?:for |per )(?:Indian )?adults?", t)
    if m:
        p["adult"] = _upper(m.group(1), m.group(2))
    m2 = re.search(rf"Rs {_NUM}(?: to {_NUM})? (?:for |per )child(?:ren)?(?: aged (\d+) to (\d+))?", t)
    if m2:
        p["child"] = _upper(m2.group(1), m2.group(2))
        if m2.group(3):
            p["child_ages"] = (int(m2.group(3)), int(m2.group(4)))
    m3 = re.search(r"free (?:for children )?under (\d+)", t) or re.search(r"children under (\d+) travel free", t)
    if m3:
        p["free_under"] = int(m3.group(1))
        if p["child"] is None:
            p["child"] = 0
            p["child_ages"] = (0, int(m3.group(1)) - 1)
    if p["adult"] is None:
        m = re.search(rf"Rs {_NUM}(?: to {_NUM})? (?:per person|a plate|per adult)", t) \
            or re.search(rf"(?i)(?:costs|Entry|Tickets|Fare|for) Rs {_NUM}(?: to {_NUM})?", t)
        if m:
            p["adult"] = _upper(m.group(1), m.group(2))
        elif re.search(r"(?i)\bfree (to see|entry)\b|entry is free|\bfree\b", t):
            p["adult"] = 0
    if p["child"] is None:
        p["child"] = p["adult"]
    return p


def party_cost(text, adults=1, child_ages=()):
    """What the whole group pays at this stop, and the sum written out so the traveller can check it."""
    p = prices(text)
    if p["adult"] is None:
        if "Rs " not in text:
            return 0, "no fee in the source"
        return None, "no price in the source"
    parts, total = [], 0
    if adults:
        parts.append(f"{adults} x Rs {p['adult']:,}")
        total += adults * p["adult"]
    groups = {}
    for age in child_ages:
        if age < p["free_under"]:
            fee = 0
        elif p["child_ages"][0] <= age <= p["child_ages"][1]:
            fee = p["child"]
        elif age < p["child_ages"][0]:
            fee = p["child"] if p["free_under"] == 0 else 0
        else:
            fee = p["adult"]                      # older children pay the adult price
        groups[fee] = groups.get(fee, 0) + 1
        total += fee
    for fee, n in sorted(groups.items(), reverse=True):
        parts.append(f"{n} x Rs {fee:,}" if fee else f"{n} free")
    return total, " + ".join(parts)


def to_min(s, mer=None):
    """'9:30' + 'am' -> 570."""
    h, _, m = s.partition(":")
    h, m = int(h), int(m or 0)
    if mer == "pm" and h != 12:
        h += 12
    if mer == "am" and h == 12:
        h = 0
    return h * 60 + m


def windows(text):
    """Opening windows in minutes. '9:30 am to 1 pm and 2 pm to 4:30 pm' -> [(570, 780), (840, 990)].
    '6 to 9 am' borrows the 'am'. 'start(s) at 6 pm' / 'shown at 5 pm and 7 pm' / 'from 4 pm' -> a short window."""
    t = " ".join(text.split())
    out = []
    for m in re.finditer(rf"{_T}\s?(am|pm)? to {_T}\s?(am|pm)", t):
        a, am, b, bm = m.groups()
        if am is None:                             # '12 to 3 pm' -> 12 pm; '6 to 9 am' -> 6 am
            am = "pm" if (bm == "pm" and int(a.split(":")[0]) in (12,) or
                          bm == "pm" and int(a.split(":")[0]) < int(b.split(":")[0])) else bm
        out.append((to_min(a, am), to_min(b, bm)))
    for m in re.finditer(rf"(?:starts? at|shown at|from|after) {_T}\s?(am|pm)(?: and {_T}\s?(am|pm))?", t):
        start = to_min(m.group(1), m.group(2))
        if not any(a <= start < b for a, b in out):
            out.append((start, start + 120))
        if m.group(3):
            s2 = to_min(m.group(3), m.group(4))
            out.append((s2, s2 + 120))
    if re.search(r"(?i)sunset", t) and not any(a <= 17 * 60 and 19 * 60 <= b for a, b in out):
        out.append((17 * 60, 19 * 60))             # 'around sunset' / 'best at sunset'
    return out


def closed_on(text):
    """{'friday': 'all day'} from 'closed on Fridays, Saturdays and Jewish holidays'; Sunday mornings -> 'morning'."""
    t = " ".join(text.split()).lower()
    out = {}
    for m in re.finditer(r"closed(?: to visitors)? on ([a-z ,]+?)(?:\.|;| during| and public| and jewish|$)", t):
        for d in DAYS:
            if d in m.group(1):
                out[d] = "morning" if f"{d} morning" in m.group(1) else "all day"
    return out


def open_for(text, day, start, end):
    """Open for the whole slot [start, end) on that day? Sources with no hours (a beach, a walk) count as open."""
    shut = closed_on(text).get(day)
    if shut == "all day" or (shut == "morning" and start < 14 * 60 + 30):
        return False
    w = windows(text)
    if not w:
        return True
    return any(a <= start and end <= b for a, b in w) or any(start <= a < end and b - a >= 45 for a, b in w)


def auto_fare(km, first=30, first_km=1.5, per_km=15):
    """The meter fare from the transport source, worked out in code: Rs 30 for 1.5 km, then Rs 15 per km."""
    return first + math.ceil(max(0, km - first_km) * per_km)


def fmt_time(m):
    h, mm = divmod(m, 60)
    mer = "am" if h < 12 else "pm"
    h = h % 12 or 12
    return f"{h}:{mm:02d} {mer}" if mm else f"{h} {mer}"


def km_from_fort_kochi(distances_text, place):
    """Read the distance table in the transport source: '| Mattancherry | 3 km | 15 minutes |' -> 3."""
    m = re.search(rf"\|\s*{re.escape(place)}[^|]*\|\s*(\d+) km", distances_text)
    return int(m.group(1)) if m else None


def leg(area_a, area_b, adults, child_ages, distances_text, water_text):
    """Getting from one stop's area to the next, with its cost worked out in code and the source it came from.
    Same area: walk. Fort Kochi <-> Mattancherry: an auto on the meter (one auto per 3 people).
    Ernakulam <-> Fort Kochi or Mattancherry: the Water Metro, per person."""
    if area_a == area_b or not area_a or not area_b:
        return None
    pair = {area_a, area_b}
    people = adults + len(child_ages)
    if pair == {"Fort Kochi", "Mattancherry"}:
        km = km_from_fort_kochi(distances_text, "Mattancherry")
        autos = math.ceil(people / 3)
        fare = auto_fare(km)
        return {"mode": f"auto on the meter, about {km} km", "cost": autos * fare,
                "sum": f"{autos} x Rs {fare}", "sources": [("transport_road.md", 1), ("transport_road.md", 4)]}
    if "Ernakulam" in pair:
        cost, how = party_cost(water_text, adults, child_ages)
        return {"mode": "Water Metro, High Court - Fort Kochi", "cost": cost, "sum": how,
                "sources": [("transport_water.md", 1)]}
    return None
