"""Exercises E8-E9 for M10.09-M10.10 (code parts).

    python3 exercises/m10_09_10_starter.py          # each check says PASS or TODO

E8 (M10.10)  loop_result(rounds, retakes=None): rounds maps the four exit-loop rounds
             "decomposition", "system_design", "debugging", "deep_dive" to scores 0-100.
             retakes (optional) maps some rounds to a retake score; a retake REPLACES that round's score
             (one retake per round, and only FAILED rounds, below 60, may be retaken: ignore others).
             The loop passes when the average of the four (after retakes) is at least 60 AND no round
             is below 40.
             Return (passed, average rounded to 1 decimal, sorted list of rounds still below 40).
E9 (M10.10)  drive_status(overall, loop_passed, resume, consent_partner):
             overall = course score 0-100; resume = "pass" or "revise"; consent_partner = True if the
             learner gave written consent for their data to go to REAL hiring partners.
             Return a dict:
               "course_drive": True if overall >= 70 and loop_passed and resume == "pass"
               "real_partners": True only if course_drive AND consent_partner
               "plan": a sorted list of what to fix, using these names:
                       "raise overall to 70", "pass the exit loop", "pass the resume review"
             Nobody is refused without a plan.
"""


def loop_result(rounds, retakes=None):
    """TODO E8"""
    raise NotImplementedError


def drive_status(overall, loop_passed, resume, consent_partner):
    """TODO E9"""
    raise NotImplementedError


def _checks():
    out = []
    try:
        out.append(("E8 a clear pass", loop_result({"decomposition": 70, "system_design": 65, "debugging": 55, "deep_dive": 80}) == (True, 67.5, [])))
        out.append(("E8 average fine, one round too low", loop_result({"decomposition": 90, "system_design": 85, "debugging": 35, "deep_dive": 80}) == (False, 72.5, ["debugging"])))
        out.append(("E8 retake fixes it", loop_result({"decomposition": 90, "system_design": 85, "debugging": 35, "deep_dive": 80}, {"debugging": 52}) == (True, 76.8, [])))
        out.append(("E8 retake of a passed round is ignored", loop_result({"decomposition": 50, "system_design": 55, "debugging": 60, "deep_dive": 58}, {"debugging": 95}) == (False, 55.8, [])))
    except NotImplementedError:
        out.append(("E8 loop_result", None))
    try:
        out.append(("E9 eligible, no consent", drive_status(74, True, "pass", False) == {"course_drive": True, "real_partners": False, "plan": []}))
        out.append(("E9 a plan, not a refusal", drive_status(66, False, "revise", True) == {"course_drive": False, "real_partners": False,
                    "plan": ["pass the exit loop", "pass the resume review", "raise overall to 70"]}))
    except NotImplementedError:
        out.append(("E9 drive_status", None))
    return out


if __name__ == "__main__":
    for name, ok in _checks():
        print(("TODO" if ok is None else "PASS" if ok else "FAIL").ljust(5), name)
