"""P4 starter: this prompt is hard-coded in Python. Move it into prompts/delivery_faq/v1.md
(with the --- header ---), add prompts/delivery_faq/CHANGELOG.md, and load it with load_prompt().
The rendered text must be IDENTICAL to what this file sends today (the test at the bottom checks it).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CITY = "Thrissur"


def old_prompt(city=CITY):
    return ("You answer delivery questions for Nila Kart. The customer is in " + city + ". "
            "Delivery inside Kerala takes 2–4 days (1–2 days in Kochi). Free above ₹999, else ₹60. "
            "Reply in 2 short sentences.")


def new_prompt(city=CITY):
    # TODO: from prompts.loader import load_prompt; return load_prompt("delivery_faq", "v1").render(city=city)
    raise NotImplementedError


if __name__ == "__main__":
    assert new_prompt() == old_prompt(), "rendered template differs from the old string"
    print("Same text. The prompt now lives in a file with a version and a changelog.")
