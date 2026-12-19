# Practice mini-project: run a model locally with Ollama (M4.09, about 70 minutes)

Not graded; the trainer gives feedback. Builds the evidence for one line of your scoping doc:
"Can the booking assistant run on an open model?"

## What to do
1. **Install and pull** (do the download BEFORE class: about 2.5 GB):
   `ollama pull qwen3:4b` (and, if you have space, `ollama pull llama3.2:3b`).
   Check: `python3 open_models/ollama_check.py`
2. **Run the M4.07 booking lab on the open model** — the same 15 messages, the same prompt, the same check:
   `LLM_PROVIDER=ollama LLM_MODEL=qwen3:4b OLLAMA_THINK=false python3 structured_demos/booking_lab.py`
3. **Run it on the hosted model you used in M4.07** (or use the recorded sample if you have no key):
   `LLM_PROVIDER=claude python3 structured_demos/booking_lab.py`
4. **Fill in `results_table.md`**: fields right /75, messages fully right /15, retries, failures,
   median seconds per message, ₹ for the 15 messages, and how each did on Malayalam and Manglish.
   `python3 ollama_lab/run_local_lab.py` runs both and writes the table for you.
5. **Write a 5-line recommendation** in `RECOMMENDATION.md` for the owner (see the template).

## Done means
- [ ] both models run on the SAME 15 messages with the SAME prompt version (write the version down)
- [ ] the results table is filled from real runs, not guesses
- [ ] the open model's **licence** is written down (from its model card) and allows commercial use
- [ ] a 5-line recommendation in plain language for a non-technical owner
- [ ] your AI use log has an entry if Antigravity or Gemini Code Assist helped you

## If your laptop can't run it
Pair with someone whose laptop can, or use a lab PC. 8 GB RAM and 5 GB free disk is the minimum
for a 4B model. If `ollama run` is very slow, close the browser tabs and try `qwen3:1.7b`.
