"""Prompt, RAG or fine-tune? The decision guide as code, run on 6 client requests.

    python3 finetune/decide.py

Always start with prompting (plus structured output and tools). Move on only when you
have MEASURED that prompting isn't enough (M4.06: improve, measure, repeat).
"""
from dataclasses import dataclass


@dataclass
class Request:
    client: str
    ask: str
    needs_facts_it_lacks: bool       # private or new KNOWLEDGE (documents, listings, policies)
    facts_change_often: bool
    prompt_score: float              # measured eval score with your best prompt (0-1)
    target: float                    # the score the client needs
    narrow_task: bool                # one small job, e.g. a label or a fixed format
    calls_per_day: int
    must_run_in_house: bool          # data can't leave the client's machines
    labelled_examples: int           # good examples you could train on


def decide(r: Request):
    if r.needs_facts_it_lacks:
        why = "it needs knowledge the model doesn't have" + (" and that changes" if r.facts_change_often else "")
        return "RAG", why + "; fine-tuning doesn't reliably teach facts, and you'd retrain on every change"
    if r.prompt_score >= r.target:
        return "PROMPT", f"the prompt already scores {r.prompt_score:.0%} (needs {r.target:.0%}); cheapest to build and change"
    if r.narrow_task and r.labelled_examples >= 300 and (r.calls_per_day >= 10_000 or r.must_run_in_house):
        return "FINE-TUNE", (f"a narrow job at {r.calls_per_day:,} calls/day" + (", in-house" if r.must_run_in_house else "")
                             + f", prompt stuck at {r.prompt_score:.0%}, {r.labelled_examples:,} labelled examples")
    return "PROMPT (improve it)", "not enough data or volume to justify fine-tuning; improve the prompt, examples and checks first"


REQUESTS = [
    Request("Kochi co-op bank", "FAQ bot on loan rules (rules change every quarter)", True, True, 0.55, 0.9, False, 3000, False, 0),
    Request("Malabar Table", "Replies in our warm, short Manglish style", False, False, 0.92, 0.9, False, 300, False, 50),
    Request("SmileLine Dental", "Sort 60,000 WhatsApp messages/day into 5 intents, on our own server", False, False, 0.81, 0.95, True, 60000, True, 2000),
    Request("Kottayam real estate", "Answer questions about our 300 current listings", True, True, 0.2, 0.9, False, 500, False, 0),
    Request("Kerala logistics firm", "Delivery note -> fixed JSON (schema output scores 99%)", False, False, 0.99, 0.98, True, 8000, False, 500),
    Request("Thrissur hospital", "'Learn all the medical knowledge in our 20 PDFs'", True, False, 0.4, 0.95, False, 1000, True, 0),
]

if __name__ == "__main__":
    for i, r in enumerate(REQUESTS, 1):
        choice, why = decide(r)
        print(f"{i}. {r.client}: {r.ask}\n   -> {choice}: {why}\n")
