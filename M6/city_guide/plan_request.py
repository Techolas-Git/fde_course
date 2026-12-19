"""Turn a traveller's plan request into checked fields (M6.16), like the structured outputs in M4.07.

  read_request("Friday, 2 adults and 2 kids aged 6 and 10, budget Rs 2,500, history")
  -> {'day': 'friday', 'budget': 2500, 'adults': 2, 'child_ages': [6, 10], 'interests': ['history'],
      'area': None, 'language': 'en', 'booking': False, 'problems': []}

This is the course stand-in (rules). With a real model you ask for the same JSON and CHECK it with validate():
a model can invent a budget or lose a child, and the plan's maths is only as good as these fields.
"""
import re

WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "ek": 1, "do": 2, "teen": 3, "char": 4,
         "randu": 2, "moonu": 3, "naalu": 4}
DAYS = {"monday": "monday", "tuesday": "tuesday", "wednesday": "wednesday", "thursday": "thursday",
        "friday": "friday", "saturday": "saturday", "sunday": "sunday",
        "somvar": "monday", "mangalvar": "tuesday", "budhvar": "wednesday", "guruvar": "thursday",
        "shukravar": "friday", "shanivar": "saturday", "ravivar": "sunday"}
INTERESTS = {"history": r"histor|itihaas|heritage|museum|palace|church|old",
             "culture": r"cultur|\bart\b|\barts\b|\bkala\b|show|kathakali|dance|music",
             "food": r"\bfood|khana|eat|seafood|meal|bhakshanam",
             "sunset": r"sunset|beach|samundar|sea\b|backwater",
             "shopping": r"shop|spice|antique|market|kharid"}
AREAS = {"fort kochi": "Fort Kochi", "mattancherry": "Mattancherry", "jew town": "Mattancherry",
         "ernakulam": "Ernakulam", "marine drive": "Ernakulam"}
HINDI = {"hai", "hain", "chahiye", "ke", "liye", "ko", "ka", "ki", "hum", "humein", "pasand", "banao", "aur", "log", "din", "mein"}
MANGLISH = {"njangal", "njan", "venam", "undu", "oru", "divasam", "peru", "aanu", "kaanan", "pokan", "ishtam"}
BOOKING = re.compile(r"(?i)\b(book|booking|reserve|reservation)\b")


def _num(w):
    return int(w) if w.isdigit() else WORDS.get(w.lower())


def read_request(q):
    low = q.lower()
    words = set(re.findall(r"[a-z]+", low))
    r = {"day": None, "budget": None, "adults": None, "child_ages": [], "interests": [], "area": None,
         "language": "en", "booking": bool(BOOKING.search(q)), "problems": []}
    r["day"] = next((v for k, v in DAYS.items() if re.search(rf"\b{k}", low)), None)
    m = re.search(r"(?:rs\.?|₹|inr)\s?([\d,]+)|([\d,]+)\s?(?:rupees|rs\b)", low)
    if m:
        r["budget"] = int((m.group(1) or m.group(2)).replace(",", ""))
    m = re.search(r"aged? ([\d ,and]+)", low)
    if m:
        r["child_ages"] = [int(x) for x in re.findall(r"\d+", m.group(1))]
    m = re.search(r"(\d+|\w+) adults?", low)
    if m and _num(m.group(1)):
        r["adults"] = _num(m.group(1))
    elif re.search(r"\b(solo|alone|just me)\b", low):
        r["adults"] = 1
    elif re.search(r"me and my (wife|husband|mother|father|friend|partner)|\bcouple\b", low):
        r["adults"] = 2
    else:
        m = re.search(r"(?:hum|we are|njangal|family of)\s?(\d+|\w+)(?: log| peru| people)?", low)
        if m and _num(m.group(1)):
            r["adults"] = _num(m.group(1)) - len(r["child_ages"])
    if r["adults"] is None:
        m = re.search(r"(\d+|\w+) (?:log|peru|people)\b", low)
        r["adults"] = _num(m.group(1)) if m and _num(m.group(1)) else None
    r["interests"] = [k for k, pat in INTERESTS.items() if re.search(pat, low)]
    r["area"] = next((v for k, v in AREAS.items() if k in low), None)
    if len(words & MANGLISH) >= 2:
        r["language"] = "ml"
    elif len(words & HINDI) >= 3:
        r["language"] = "hi"
    return validate(r)


def validate(r):
    """Check the fields before any maths uses them (the same checks apply to a model's JSON)."""
    p = r["problems"]
    if r["booking"]:
        return r
    if r["day"] not in DAYS.values():
        p.append("no day of the week: ask which day (closing days depend on it)")
    if not isinstance(r["budget"], int) or r["budget"] <= 0:
        p.append("no budget: ask for one")
    if not isinstance(r["adults"], int) or not 1 <= r["adults"] <= 20:
        p.append("group size unclear: ask how many people")
    if any(not 0 <= a <= 17 for a in r["child_ages"]):
        p.append("a child's age looks wrong")
    if not r["interests"]:
        r["interests"] = ["history"]                  # a sensible default, said in the plan
        r["default_interest"] = True
    return r
