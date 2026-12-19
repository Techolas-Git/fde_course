"""Run the booking lab on two models and write results_table.md.

    python3 ollama_lab/run_local_lab.py --a replay:hosted --b replay:local          # sample
    python3 ollama_lab/run_local_lab.py --a claude --b ollama:qwen3:4b              # real
"""
import argparse
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from structured_demos.booking_lab import FIELDS, load, run
from open_models.compare_hosted_vs_local import client
from prompts.loader import load_prompt


def lang_score(rows, results, lang):
    pairs = [(r, g) for r, g in results if r["lang"] == lang]
    ok = sum(1 for r, g in pairs if g and all((g[f] or "").__str__().lower() == (r["expected"][f] or "").__str__().lower() for f in FIELDS))
    return f"{ok}/{len(pairs)}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", default="replay:hosted")
    ap.add_argument("--b", default="replay:local")
    a = ap.parse_args()
    rows = load()
    lines = [f"# Results: booking extraction, 15 messages (prompt booking_extract {load_prompt('booking_extract').version})", "",
             "| Model | Fields right /75 | Fully right /15 | English /5 | Malayalam /5 | Manglish /5 |", "|---|---|---|---|---|---|"]
    for spec in (a.a, a.b):
        llm = client(spec)
        print(f"== {spec}")
        right, perfect, results = run(llm, rows, verbose=False)
        name = getattr(llm, "model", spec)
        lines.append(f"| {spec} | {right} | {perfect} | {lang_score(rows, results, 'en')} | "
                     f"{lang_score(rows, results, 'ml')} | {lang_score(rows, results, 'manglish')} |")
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results_table.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
