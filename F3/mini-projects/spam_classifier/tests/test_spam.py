"""Your tests (at least 3). Run from spam_classifier/:  python3 -m pytest -q"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from spam.data import load


def test_no_duplicate_texts_after_loading():
    df = load(verbose=False)
    assert df["text"].duplicated().sum() == 0


# TODO: test that the pipeline runs on a new message and returns 0 or 1
# TODO: test that a real bank OTP message is NOT blocked
# TODO: one more test you think matters (a known scam is blocked? no message in both train and test?)
