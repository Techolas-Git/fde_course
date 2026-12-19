<!-- Add these two sections to your README (the F2 README Template v2). Keep the rest of the template. -->

## Evals
- **Eval set:** 20 booking conversations (`evals/my_eval.jsonl`): N English, N Manglish, N Malayalam script. Covers every rule from the scoping doc: <list them>.
- **Injection tests:** N attacks from the course attack list, in `tests/test_injection.py`. All pass / N fail (say which).
- **Model:** <provider and model>, prompt caching ON (stable prompt N tokens; saving ₹N per 1,000 chats, measured).
- **Result:** N/20 correct (N%). By language: English N/N, Manglish N/N, Malayalam N/N.
- **What fails, and why:** <one line each>.

## Result against the success metric
The success metric we agreed with <owner> on <date>: "<copy it exactly from the scoping doc>".
- **Where we are:** <what the evals show, in plain words, with the number>
- **What still has to happen to prove it:** <for example: a 1-month trial counting missed Saturday calls>
- **Cost to run:** about ₹N a month at N chats a day (cost calculator, prices checked <date>), with a ₹N daily spending cap.
