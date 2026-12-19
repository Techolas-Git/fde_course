"""M7.10 · Word error rate (WER): how many words speech-to-text got wrong.

    WER = (substitutions + deletions + insertions) / words in the reference

    python3 voice/wer.py "book for four at eight" "book for for at eighty"

WER hides what matters most in a booking: one wrong NUMBER ruins the booking even at a low WER.
key_details() pulls out the numbers, times and days, so you can check those separately.
"""
import re
import sys

NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
                "ten": 10, "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "eighty": 80}
# Malayalam and Manglish number words, so key details work in all three (add more as you meet them)
NUMBER_WORDS.update({"ഒന്ന്": 1, "രണ്ട്": 2, "മൂന്ന്": 3, "നാല്": 4, "അഞ്ച്": 5, "ആറ്": 6, "ഏഴ്": 7, "എട്ട്": 8, "എട്ടു": 8,
                     "onnu": 1, "randu": 2, "moonu": 3, "naalu": 4, "anju": 5, "aaru": 6, "ezhu": 7, "ettu": 8})
DAYS = {"monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday", "today", "tomorrow"}


def tokens(text):
    """Split on spaces and punctuation only. (A \\w+ pattern would drop Malayalam vowel signs, so
    'ചെയ്യണം' and 'ചെയ്യണോ' would look the same.)"""
    return re.findall(r"[^\s.,!?;:\"()]+", text.lower())


def edit_counts(ref, hyp):
    """(substitutions, deletions, insertions) to turn ref into hyp, word by word (Levenshtein)."""
    n, m = len(ref), len(hyp)
    d = [[(0, 0, 0, 0)] * (m + 1) for _ in range(n + 1)]          # (cost, sub, del, ins)
    for i in range(1, n + 1):
        d[i][0] = (i, 0, i, 0)
    for j in range(1, m + 1):
        d[0][j] = (j, 0, 0, j)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if ref[i - 1] == hyp[j - 1]:
                d[i][j] = d[i - 1][j - 1]
                continue
            c, s, dl, ins = d[i - 1][j - 1]
            sub = (c + 1, s + 1, dl, ins)
            c, s, dl, ins = d[i - 1][j]
            dele = (c + 1, s, dl + 1, ins)
            c, s, dl, ins = d[i][j - 1]
            inse = (c + 1, s, dl, ins + 1)
            d[i][j] = min(sub, dele, inse)
    return d[n][m][1:]


def wer(reference, heard):
    ref, hyp = tokens(reference), tokens(heard)
    if not ref:
        return 0.0 if not hyp else 1.0
    s, dl, ins = edit_counts(ref, hyp)
    return (s + dl + ins) / len(ref)


def key_details(text):
    """Numbers, number words and days: the words a booking cannot get wrong."""
    out = []
    for t in tokens(text):
        if t.isdigit():
            out.append(int(t))
        elif t in NUMBER_WORDS:
            out.append(NUMBER_WORDS[t])
        elif t in DAYS:
            out.append(t)
    return out


def details_ok(reference, heard):
    return key_details(reference) == key_details(heard)


if __name__ == "__main__":
    ref, hyp = (sys.argv[1:3] + ["I want a table for four at eight", "I want a table for for at eighty"])[:2] if len(sys.argv) < 3 else sys.argv[1:3]
    print(f"reference: {ref}\nheard:     {hyp}")
    s, dl, ins = edit_counts(tokens(ref), tokens(hyp))
    print(f"substitutions {s}, deletions {dl}, insertions {ins} -> WER {wer(ref, hyp):.0%}")
    print(f"key details: said {key_details(ref)} · heard {key_details(hyp)} -> {'OK' if details_ok(ref, hyp) else 'WRONG: confirm out loud'}")
