"""A tiny byte-level BPE tokenizer, the same idea GPT-style tokenizers use, small enough to read.

How it learns (train):
  1. Start with bytes. Every piece of text is a list of UTF-8 bytes (an English letter = 1 byte,
     a Malayalam letter = 3 bytes).
  2. Count which pair of neighbouring pieces appears most often in the training text.
  3. Glue that pair into one new piece (a "merge"). Repeat N times.
Common English chunks ("the", "ing", " car") end up as single tokens. Text the tokenizer
rarely saw (like Malayalam, if it was trained on English) stays split into many small pieces.

    tok = MiniBPE.train(open("data/bpe_training_english.txt").read(), merges=400)
    tok.tokens("I need an appointment")   ->  list of token strings
"""
import re
from collections import Counter

PRE = re.compile(r" ?[^\s]+|\s+")   # split into words, keeping the space in front (like GPT-2)


class MiniBPE:
    def __init__(self, merges):
        self.merges = merges                      # list of (a, b) byte-string pairs, in learnt order
        self.rank = {p: i for i, p in enumerate(merges)}

    @classmethod
    def train(cls, text, merges=400):
        words = Counter(PRE.findall(text))
        seqs = {w: [bytes([c]) for c in w.encode("utf-8")] for w in words}
        learnt = []
        for _ in range(merges):
            pairs = Counter()
            for w, n in words.items():
                s = seqs[w]
                for a, b in zip(s, s[1:]):
                    pairs[(a, b)] += n
            if not pairs:
                break
            (a, b), _ = pairs.most_common(1)[0]
            learnt.append((a, b))
            for w in words:
                s, out, i = seqs[w], [], 0
                while i < len(s):
                    if i < len(s) - 1 and s[i] == a and s[i + 1] == b:
                        out.append(a + b); i += 2
                    else:
                        out.append(s[i]); i += 1
                seqs[w] = out
        return cls(learnt)

    def _encode_word(self, w):
        s = [bytes([c]) for c in w.encode("utf-8")]
        while len(s) > 1:
            pairs = [(self.rank.get((a, b), 10 ** 9), i) for i, (a, b) in enumerate(zip(s, s[1:]))]
            r, i = min(pairs)
            if r == 10 ** 9:
                break
            s = s[:i] + [s[i] + s[i + 1]] + s[i + 2:]
        return s

    def encode(self, text):
        out = []
        for w in PRE.findall(text):
            out += self._encode_word(w)
        return out

    def tokens(self, text):
        """Readable tokens. A piece that is only part of a Malayalam letter shows as <xx> bytes."""
        res = []
        for t in self.encode(text):
            try:
                res.append(t.decode("utf-8"))
            except UnicodeDecodeError:
                res.append("<" + t.hex() + ">")
        return res
