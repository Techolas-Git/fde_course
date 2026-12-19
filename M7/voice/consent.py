"""M7.10 · Recording consent: ask first, record only after a clear yes, keep it short, delete on time.

    python3 voice/consent.py         # three callers: yes, no, and unclear

Rules the course uses (have the client's lawyer confirm them for a real deployment; India's DPDP Act 2023 asks for
consent that is free, specific, informed and clear, for a stated purpose):
  - say WHO is calling or answering, that it's an AI assistant, WHY you record, and for HOW long you keep it
  - nothing is recorded before the yes; "no" still gets full service, just without the recording
  - unclear answer -> ask once more, then treat it as no
  - audio kept 30 days (the client's rule), transcripts without phone numbers, deleted on request
"""
import re

SCRIPT_EN = ("Hello, this is the booking assistant for Malabar Table, an AI assistant. "
             "May I record this call so we can check your booking is right? We keep recordings for 30 days. "
             "Please say yes or no.")
SCRIPT_ML_NOTE = "Malayalam version: write it with a Malayalam speaker on the team and test it on 3 people before use."
RETENTION_DAYS = 30

YES = re.compile(r"(?i)\b(yes|yeah|ok|okay|sure|fine|sari|aam|aamam|shari)\b")
NO = re.compile(r"(?i)\b(no|nope|don't|do not|venda|illa|vendaa)\b")


class ConsentFlow:
    def __init__(self):
        self.recording, self.asked, self.state, self.log = False, 0, "ask", []

    def say(self):
        self.asked += 1
        return SCRIPT_EN if self.asked == 1 else "Sorry, I didn't catch that. May I record this call? Yes or no?"

    def hear(self, words):
        if NO.search(words):                       # check NO first: "no, not okay" must not count as yes
            self.state, self.recording = "no", False
            reply = "No problem, I won't record. How can I help with your booking?"
        elif YES.search(words):
            self.state, self.recording = "yes", True
            reply = "Thank you. How can I help with your booking?"
        elif self.asked >= 2:
            self.state, self.recording = "no", False
            reply = "I'll continue without recording. How can I help with your booking?"
        else:
            return self.say()
        self.log.append({"consent": self.state, "asked": self.asked, "words": words})
        return reply


def storage_policy():
    return {"audio": f"only if consent == yes; delete after {RETENTION_DAYS} days",
            "transcript": "phone numbers masked; kept with the booking",
            "on request": "delete audio + transcript within 30 days; confirm to the caller",
            "never": "train or demo on callers' audio; course labs use course-made recordings only"}


if __name__ == "__main__":
    for caller in (["yes, that's fine"], ["no thanks"], ["what?", "hmm"]):
        flow = ConsentFlow()
        print("BOT:", flow.say())
        for w in caller:
            print("CALLER:", w)
            print("BOT:", flow.hear(w))
        print(f"-> recording: {flow.recording}\n")
    for k, v in storage_policy().items():
        print(f"{k:<12} {v}")
