"""Hand-made number features from an SMS, for the first half of F3.17 (before TF-IDF).
Each one is something a person might notice: is there a link? money? shouting?"""
import re
from pathlib import Path
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
URGENT = re.compile(r"\b(urgent|immediately|today|tonight|now|expire[sd]?|blocked|suspended|last chance)\b", re.I)
MONEY = re.compile(r"\b(rs\.?|₹|inr|lakh|cash|prize|won|win|free|loan)\b", re.I)


def features(texts):
    s = pd.Series(list(texts))
    return pd.DataFrame({
        "length": s.str.len(),
        "digits": s.str.count(r"\d"),
        "has_link": s.str.contains(r"http|www\.|\.in/|\.co/|bit\.ly", case=False).astype(int),
        "money_words": s.apply(lambda t: len(MONEY.findall(t))),
        "urgent_words": s.apply(lambda t: len(URGENT.findall(t))),
        "capitals": s.str.count(r"[A-Z]"),
        "exclaims": s.str.count("!"),
    })


def load_sms():
    df = pd.read_csv(DATA / "sms_course_india.csv").drop_duplicates("text").reset_index(drop=True)
    df["y"] = (df["label"] == "spam").astype(int)
    return df
