"""M7.11 · LLM-as-judge for cover letters, with the M6.12 bias checks. Rules first, the judge second.

    python3 agent_evals/judge.py

1. Hard checks in code first: fact_check (no invented facts), length, the job's name. A letter that fails these
   never reaches the judge.
2. The judge scores what code can't: specific to the job? clear? polite? (1-5 each, with a reason)
3. Check the judge before you trust it:
   position bias  compare A vs B, then B vs A: a fair judge picks the same letter both times
   length bias    a longer letter must not win just for being longer
   agreement      on 10 letters a person also scored, does the judge agree at least 8 times?
The JUDGE here is the course stand-in with a deliberate 'prefers the first letter' habit so you can see the
swap test catch it. With AGENT_MODEL=claude/openai a real model judges (VERIFY, capped key).
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from jobhunt.fact_check import fact_check, load_resume      # noqa: E402
from job_board.api import get_job                           # noqa: E402

RUBRIC = "Score 1-5 each: specific (names the job and why this person fits), clear (short sentences), polite. One reason each."

GOOD = ("Dear Hiring Team, I am applying for the Junior Forward Deployed Engineer role at Vembanad Fintech. "
        "I use Python and LLM APIs, and in a course project I built a city travel guide with cited answers and an "
        "evaluation report. I enjoy explaining results to people, which this role needs. Thank you for your time. Regards, Arjun")
VAGUE = ("Dear Sir/Madam, I am very interested in your esteemed company and I am a hard-working, passionate person "
         "who loves learning new things and can adapt to any environment and will give my best to the organisation "
         "in every possible way. I believe I would be a great fit. Thank you. Regards, Arjun")
INVENTED = GOOD.replace("in a course project", "as a senior engineer for 5 years at Infopark")


def hard_checks(letter, resume, job):
    problems = fact_check(letter, resume, job)
    words = len(letter.split())
    if not 40 <= words <= 180:
        problems.append(f"{words} words (40-180)")
    return problems


def stand_in_judge(first, second):
    """Pairwise: which letter is better? Course stand-in WITH a position bias (it leans to the first letter)."""
    def score(t):
        return 2 * bool(re.search(r"(?i)role|engineer|vembanad", t)) + len(re.findall(r"(?i)python|llm|cited|evaluation", t)) \
            - len(re.findall(r"(?i)passionate|esteemed|hard-working|any environment", t))
    a, b = score(first) + 1.5, score(second)                      # +1.5: the bias, on purpose
    return "first" if a >= b else "second"


def swap_test(x, y, judge=stand_in_judge):
    one = judge(x, y)
    two = judge(y, x)
    pick1 = x if one == "first" else y
    pick2 = y if two == "first" else x
    return pick1 is pick2, pick1, pick2


if __name__ == "__main__":
    resume, job = load_resume("R04"), get_job("J005")
    for name, letter in (("GOOD", GOOD), ("VAGUE", VAGUE), ("INVENTED", INVENTED)):
        p = hard_checks(letter, resume, job)
        print(f"{name:<9} hard checks: {'pass' if not p else 'FAIL ' + json.dumps(p)}")
    print("\nOnly letters that pass go to the judge. Swap test (same pair, both orders):")
    names = {GOOD: "GOOD", VAGUE: "VAGUE"}
    for x, y in ((GOOD, VAGUE),):
        same, p1, p2 = swap_test(x, y)
        print(f"  GOOD vs VAGUE -> {names[p1]}; VAGUE vs GOOD -> {names[p2]}: "
              + ("consistent" if same else "INCONSISTENT: position bias, don't trust a single order"))
    close = GOOD.replace(" and an evaluation report", "")
    same, p1, p2 = swap_test(GOOD, close)
    print(f"  two close letters -> {'consistent' if same else 'INCONSISTENT: the judge picked whichever came first'}")
    print("\nFix: judge both orders and count a win only if both agree; score with a rubric (1-5 + reason) instead of")
    print("'which is better'; check agreement with a person on 10 letters before trusting it.")
