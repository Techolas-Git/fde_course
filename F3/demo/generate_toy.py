"""F3.23: writing one token at a time. A toy "language model" that only knows which word followed which
in data/bpe_training_english.txt (a bigram model). A real LLM is vastly bigger and looks at the whole
sentence, but the LOOP is the same: predict the next token, add it, repeat."""
import pathlib, re
from collections import Counter, defaultdict

text = (pathlib.Path(__file__).resolve().parents[1] / "data" / "bpe_training_english.txt").read_text().lower()
words = re.findall(r"[a-z]+|[.?]", text)
nxt = defaultdict(Counter)
for a, b in zip(words, words[1:]):
    nxt[a][b] += 1

def generate(start, n=10):
    out = start.split()
    for step in range(n):
        options = nxt[out[-1]].most_common(3)
        if not options:
            break
        word = options[0][0]                       # greedy: always the most likely next word
        print(f"  step {step + 1:>2}: after '{out[-1]}' the top guesses are "
              + ", ".join(f"{w} ({c})" for w, c in options) + f"  -> '{word}'")
        out.append(word)
        if word == ".":
            break
    return " ".join(out)

print("Prompt: 'the customer'")
print("Result:", generate("the customer"))
