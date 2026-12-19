"""F3.23: the same request in English, Malayalam and Manglish, through a tokenizer.
Uses the course mini-tokenizer (common/mini_bpe.py) trained on English text only, which is roughly
what happens in big tokenizers: they see far more English than Malayalam during training."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common.mini_bpe import MiniBPE

ROOT = pathlib.Path(__file__).resolve().parents[1]
tok = MiniBPE.train((ROOT / "data" / "bpe_training_english.txt").read_text(encoding="utf-8"), merges=400)
print(f"tokenizer: {len(tok.merges)} merges learnt from English text\n")

SENTENCES = {
    "English":   "I need an appointment tomorrow morning at 10.",
    "Manglish":  "Enikku naale raavile 10 manikku oru appointment venam.",
    "Malayalam": "എനിക്ക് നാളെ രാവിലെ 10 മണിക്ക് ഒരു അപ്പോയിന്റ്മെന്റ് വേണം.",
}
counts = {}
for lang, s in SENTENCES.items():
    t = tok.tokens(s)
    counts[lang] = len(t)
    print(f"{lang:<10} {len(s):>3} characters  {len(s.encode('utf-8')):>3} bytes  {len(t):>3} tokens")
    shown = " | ".join(t[:12]) + (" | ..." if len(t) > 12 else "")
    print(f"           {shown}\n")

e = counts["English"]
for lang in ("Manglish", "Malayalam"):
    print(f"{lang} uses {counts[lang] / e:.1f}x the tokens of English")

# What that means for cost. EXAMPLE price only: check your provider's price page.
price_per_million = 250       # ₹ per 1,000,000 input tokens (made-up round number for the maths)
msgs_per_month = 30 * 2000    # a clinic's booking bot: 2,000 messages a day
print(f"\nCost of {msgs_per_month:,} messages a month at an example ₹{price_per_million} per million tokens:")
for lang, n in counts.items():
    print(f"  {lang:<10} ₹{n * msgs_per_month * price_per_million / 1e6:>7,.0f}")
