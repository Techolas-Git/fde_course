"""Load SMS messages: the course's Indian-style set, plus the public UCI SMS Spam Collection if you have it.

UCI file: download sms+spam+collection.zip from https://archive.ics.uci.edu/dataset/228/sms+spam+collection
(Almeida & Hidalgo, 2011, CC BY 4.0), unzip, and put the file `SMSSpamCollection` in the data/ folder.
"""
from pathlib import Path
import pandas as pd

_ROOT = Path(__file__).resolve().parents[3]          # F3/ (or F3-solutions/)
DATA = _ROOT / "data" if (_ROOT / "data" / "sms_course_india.csv").exists() else _ROOT.parent / "F3" / "data"


def load(include_uci=True, verbose=True):
    df = pd.read_csv(DATA / "sms_course_india.csv")
    uci = DATA / "SMSSpamCollection"
    if include_uci and uci.exists():
        u = pd.read_csv(uci, sep="\t", header=None, names=["label", "text"], quoting=3, encoding="utf-8")
        u.insert(0, "source", "uci")
        df = pd.concat([df, u], ignore_index=True)
    before = len(df)
    df = df.drop_duplicates("text").reset_index(drop=True)   # same text in train AND test = leakage
    df["y"] = (df["label"] == "spam").astype(int)
    if verbose:
        print(f"Loaded {before} messages, {before - len(df)} exact duplicates dropped → {len(df)} "
              f"({df['y'].sum()} spam, {(1 - df['y']).sum()} ham). Sources: {sorted(df['source'].unique())}")
    return df
