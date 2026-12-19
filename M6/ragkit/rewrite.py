"""Query rewriting (M6.09): turn the question a person TYPED into the query a search engine NEEDS.

  condense(followup, history)  "and for sick leave?" + history  ->  "how many sick leave days do I get in a year"
  translate(q)                 Manglish / Malayalam -> English search words (the documents are in English)
  multi_query(q)               a few rewordings, searched separately and fused with RRF
  hyde(q)                      search with a GUESSED answer instead of the question (Hypothetical Document Embeddings)
  split(q)                     "Compare A and B" -> two questions, searched separately (M6.10 uses this)

Each function has a PROMPT for a real model and a course stand-in (rules, offline) so the demos run anywhere.
The stand-ins are deliberately simple; the slides show where a real model does better.
"""
import re
from .lexical import tokens

CONDENSE_PROMPT = """Rewrite the user's last message as ONE standalone search query, using the conversation for missing
details (what "it", "that", "and for ..." refer to). Keep names, codes and numbers exactly. Reply with the query only."""
TRANSLATE_PROMPT = """Translate this Malayalam or Manglish (Malayalam in English letters) question into a short English
search query. Keep codes, names and numbers exactly. Reply with the query only."""
MULTI_PROMPT = """Write 3 different short search queries that could find the answer to this question in an HR policy.
Use different words for the same idea. One per line."""
HYDE_PROMPT = """Write 2 sentences that a company HR policy might contain to answer this question. It's fine to guess
numbers: this text is only used for searching, never shown to the user."""
SPLIT_PROMPT = """If this question asks about two or more things, split it into separate questions, one per line.
Otherwise repeat it unchanged."""

FOLLOWUP_START = re.compile(r"^(and|what about|how about|also|but|ok|okay|then|same)\b|\b(it|that|this|those|them|one)\b", re.I)
QWORDS = {"how", "many", "much", "what", "when", "where", "which", "who", "why", "can", "do", "does", "is", "are",
          "need", "get", "about", "also", "and", "for", "same", "ok", "okay", "then", "but", "one", "days", "day"}


def condense(followup, history, llm=None):
    """history: list of earlier user questions, oldest first."""
    if llm:
        convo = "\n".join(f"User: {h}" for h in history)
        return llm(CONDENSE_PROMPT, f"{convo}\nUser: {followup}")
    if not history or (len(tokens(followup)) > 4 and not FOLLOWUP_START.search(followup)):
        return followup                                   # already standalone
    last = history[-1]
    new = [w for w in tokens(followup) if w not in QWORDS]
    # keep the question frame of the last question, swap in the new topic words
    frame = [w for w in re.findall(r"[A-Za-z0-9'-]+", last)]
    keep = [w for w in frame if w.lower() not in {"casual", "sick", "earned", "maternity", "paternity", "bereavement",
                                                    "kochi", "thiruvananthapuram", "metro", "tier", "bengaluru", "mumbai",
                                                    "delhi", "pune", "coimbatore", "car", "bike", "two-wheeler",
                                                    "kakkanad", "technopark", "vyttila", "infopark", "office?"}]
    return " ".join(keep + new)


GLOSS = {  # Manglish / Malayalam -> English (a real model needs no list)
    "ethra": "how many", "ethrayanu": "how much cost", "divasam": "days", "divasathe": "days", "kittum": "get",
    "kittuo": "get", "kittumo": "get", "leave": "leave", "avadhi": "leave", "lieve": "leave",
    "sambalam": "salary", "shambalam": "salary", "eppol": "when", "eppozha": "when", "eppo": "when", "evide": "where",
    "enthu": "what", "entha": "what", "venam": "need", "veno": "need", "venda": "not needed", "pani": "work",
    "veettil": "home", "veetil": "home", "ninnu": "from", "cheyyam": "can", "cheyyamo": "can", "pattumo": "can",
    "aazhchayil": "per week", "azhchayil": "per week", "kooduthal": "more", "certificate": "certificate",
    "doctorude": "doctor", "panam": "money", "thirichu": "back", "vandi": "vehicle", "bike": "two-wheeler",
    "kilometer": "km", "km": "km", "bhakshanam": "food meal", "oonu": "meal", "canteenil": "canteen",
    "shuttle": "shuttle", "samayam": "time", "submit": "submit", "cheyyanam": "do", "cheyyano": "do", "form": "form", "evideya": "where",
    "അവധി": "leave", "എത്ര": "how many", "ദിവസം": "days", "കിട്ടും": "get", "ശമ്പളം": "salary",
    "വീട്ടിൽ": "home", "ജോലി": "work", "എപ്പോൾ": "when", "ഡോക്ടർ": "doctor", "സർട്ടിഫിക്കറ്റ്": "certificate",
    "അസുഖം": "sick", "യാത്ര": "travel", "ഭക്ഷണം": "food meal",
    "sick": "sick", "casual": "casual", "probation": "probation", "lta": "LTA", "pf": "PF",
    "per": "per", "week": "week", "month": "month", "claim": "claim", "travel": "travel", "da": "daily allowance",
}
MALAYALAM = re.compile(r"[\u0D00-\u0D7F]")


def looks_manglish(q):
    words = re.findall(r"[\w\u0D00-\u0D7F]+", q.lower())
    return bool(MALAYALAM.search(q)) or sum(w in GLOSS and GLOSS[w] != w for w in words) >= 2


def translate(q, llm=None):
    if llm:
        return llm(TRANSLATE_PROMPT, q)
    if not looks_manglish(q):
        return q
    words = re.findall(r"[\w\u0D00-\u0D7F'-]+", q.lower())
    return " ".join(GLOSS.get(w, w) for w in words if GLOSS.get(w, w) and GLOSS.get(w) != "")


SYNONYMS = {"doctor's note": "medical certificate", "note": "certificate", "unwell": "sick", "bike": "two-wheeler",
            "boss": "manager", "holiday": "leave", "day off": "casual leave", "trial period": "probation",
            "challan": "traffic fine", "stolen": "lost", "food": "meal canteen", "salary": "pay",
            "day back": "compensatory off comp-off", "sunday": "weekend", "worked": "work"}


def multi_query(q, llm=None, n=3):
    if llm:
        return [x.strip() for x in llm(MULTI_PROMPT, q).splitlines() if x.strip()][:n]
    out = [q]
    low = q.lower()
    v = low
    for a, b in SYNONYMS.items():
        if a in v:
            v = v.replace(a, b)
    if v != low:
        out.append(v)
    kw = " ".join(w for w in tokens(v) if w not in QWORDS)
    if kw and kw not in out:
        out.append(kw)
    return out[:n]


def hyde(q, llm=None):
    """Course stand-in: rewrites the question as a statement using policy words. A real model writes a
    plausible policy paragraph, which lands near the real paragraph in embedding space."""
    if llm:
        return llm(HYDE_PROMPT, q)
    v = multi_query(q)[-1]
    return f"The policy says that {v}. Employees should follow the process and limits in this section."


def split(q, llm=None):
    if llm:
        return [x.strip() for x in llm(SPLIT_PROMPT, q).splitlines() if x.strip()]
    m = re.match(r"(?i)compare (.+?) (?:for|between) (.+?) (?:vs\.?|versus|and) (.+?)[?.]?$", q.strip())
    if m:
        topic, a, b = m.groups()
        return [f"{topic} for {a}", f"{topic} for {b}"]
    m = re.match(r"(?i)compare (.+?) (?:vs\.?|versus|and) (.+?)[?.]?$", q.strip())
    if m:
        return [m.group(1), m.group(2)]
    parts = re.split(r"\?\s+(?=[A-Z])|;\s*|\s+and also\s+", q.strip())
    return [p.strip().rstrip("?") + "?" for p in parts if len(p.strip()) > 3] if len(parts) > 1 else [q]
