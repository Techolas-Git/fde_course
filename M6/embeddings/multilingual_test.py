"""M6.01 lab: does a Malayalam (or Manglish) question find the right English policy line?

Run:  python3 embeddings/multilingual_test.py [--model course|bge-m3|openai]
With the course embedder the Malayalam column fails: it only matches letters it has seen.
That failure is the lesson: you need a multilingual model (bge-m3) for this. Run it again with --model bge-m3.
"""
import argparse, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ragkit.embed import get_embedder

POLICY = [
    "Casual leave: 12 days per year, no carry forward, 1 working day notice.",
    "Sick leave of more than 2 consecutive days needs a medical certificate from a registered doctor.",
    "Confirmed employees can work from home up to 2 days a week, with their manager's approval.",
    "Submit expense claims in People Hub within 30 days of the expense.",
    "Women employees get 26 weeks of paid maternity leave for the first two children.",
]
# (expected policy line, English, Malayalam, Manglish)
QUESTIONS = [
    (0, "How many casual leave days do I get?", "എനിക്ക് ഒരു വർഷം എത്ര ദിവസം കാഷ്വൽ ലീവ് കിട്ടും?", "enikku ethra divasam casual leave kittum?"),
    (1, "Do I need a doctor's certificate for sick leave?", "സിക്ക് ലീവിന് ഡോക്ടറുടെ സർട്ടിഫിക്കറ്റ് വേണോ?", "sick leave nu doctor certificate veno?"),
    (2, "How many days a week can I work from home?", "ആഴ്ചയിൽ എത്ര ദിവസം വീട്ടിൽ നിന്ന് ജോലി ചെയ്യാം?", "aazhchayil ethra divasam work from home cheyyam?"),
    (3, "What is the deadline to submit a bill for reimbursement?", "ബില്ലുകൾ എത്ര ദിവസത്തിനുള്ളിൽ സമർപ്പിക്കണം?", "bill ethra divasathinullil submit cheyyanam?"),
    (4, "How long is maternity leave?", "പ്രസവാവധി എത്ര ആഴ്ചയാണ്?", "maternity leave ethra aazhcha aanu?"),
]

ap = argparse.ArgumentParser()
ap.add_argument("--model", default="course")
args = ap.parse_args()

faq = [l.split("\t")[1].strip() for l in open("data/faq_200.tsv")]
emb = get_embedder(args.model, fit_texts=POLICY + faq)
P = emb.embed(POLICY)
print(f"model: {emb.model_id}\n")
print(f"{'question':10s} {'English':>14s} {'Malayalam':>14s} {'Manglish':>14s}")
score = {"English": 0, "Malayalam": 0, "Manglish": 0}
for exp, *qs in QUESTIONS:
    cells = []
    for lang, q in zip(score, qs):
        s = P @ emb.embed([q])[0]
        best = int(s.argmax())
        ok = best == exp and s[exp] > 0   # all zeros = nothing matched at all
        score[lang] += ok
        cells.append(f"{'OK ' if ok else 'MISS'} {s[exp]:.2f}")
    print(f"policy {exp + 1:<3d} {cells[0]:>14s} {cells[1]:>14s} {cells[2]:>14s}")
print("\ncorrect line ranked first: " + "   ".join(f"{k} {v}/5" for k, v in score.items()))
print("(the number is the similarity to the right policy line)")
