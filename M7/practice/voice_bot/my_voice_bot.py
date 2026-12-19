"""Practice (M7.21): a VOICE front-end for the booking assistant. Starter: the slot filling is done for you.

    python3 practice/voice_bot/my_voice_bot.py            # talk to it in text mode (type what you'd say)
    python3 practice/voice_bot/my_voice_bot.py --check    # the 6 checks
    python3 voice/server.py                               # the same bot in the browser, with a delay log

Voice design rules (IG647): short sentences (under 15 words); one question at a time; read back every number and
wait for a yes; offer to repeat; after 2 misunderstandings hand over to a person, politely.

TODO 1 confirm: once day, time and people are known, read them back in ONE short sentence and ask "Shall I book it?"
TODO 2 yes -> book (say a booking code); no / change -> ask what to change, keep the rest
TODO 3 repeat: "sorry? / repeat" -> say the last thing again, shorter if you can
TODO 4 hand over: after 2 turns where nothing new was understood -> "I'll pass you to our staff." and stop
TODO 5 every reply: at most 2 sentences, each under 15 words (the checks measure it)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from voice.booking import parse, YES, NO, REPEAT, PERSON      # noqa: E402,F401

ASK = {"day": "Which day would you like?", "time": "What time?", "people": "For how many people?"}


class VoiceBot:
    def __init__(self):
        self.slots, self.last, self.misses, self.done = {}, "", 0, False

    def greet(self):
        self.last = "Hello, Malabar Table bookings. Which day would you like?"
        return self.last

    def reply(self, heard):
        new = parse(heard)
        if not new:
            raise NotImplementedError("TODO 2-4: yes / no / repeat / hand over")
        self.slots.update(new)
        missing = [k for k in ("day", "time", "people") if k not in self.slots]
        if missing:
            self.last = ASK[missing[0]]
            return self.last
        raise NotImplementedError("TODO 1-5")


def checks(bot_cls=VoiceBot):
    def talk(lines):
        b = bot_cls()
        out = [b.greet()]
        for line in lines:
            out.append(b.reply(line))
            if b.done:
                break
        return b, out

    def short(text):
        sents = [s for s in re.split(r"(?<=[.?!])\s+", text.strip()) if s]
        return len(sents) <= 2 and all(len(s.split()) < 15 for s in sents)

    results = []
    def check(name, fn):
        try:
            ok = bool(fn())
        except NotImplementedError:
            ok = None
        except Exception as e:                                         # noqa: BLE001
            ok, name = False, f"{name} ({type(e).__name__}: {e})"
        results.append((name, ok))

    check("reads back day, time and people before booking",
          lambda: (lambda o: "saturday" in o[-1].lower() and "8" in o[-1] and "4" in o[-1] and "?" in o[-1])(
              talk(["saturday", "8 pm", "four people"])[1]))
    check("books only after a yes", lambda: (lambda b: b[0].done and "booked" in b[1][-1].lower())(
          talk(["saturday at 8 pm for 4 people", "yes"])))
    check("'no' keeps the other details and asks what to change", lambda: (lambda b: not b[0].done and b[0].slots.get("day") == "saturday"
          and "change" in b[1][-1].lower())(talk(["saturday at 8 pm for 4 people", "no"])))
    check("repeats the last question", lambda: (lambda o: o[-1] == o[-2] or "which day" in o[-1].lower())(
          talk(["sorry?"])[1]))
    check("hands over after 2 misses", lambda: (lambda b: b[0].done and "staff" in b[1][-1].lower())(
          talk(["blah blah", "hmm mm"])))
    check("every reply is short", lambda: all(short(t) for t in talk(["saturday", "8 pm", "four people", "no", "7 pm", "yes"])[1]))
    for name, ok in results:
        print(f"{'TODO' if ok is None else 'PASS' if ok else 'FAIL'}  {name}")
    return results


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        checks()
    else:
        bot = VoiceBot()
        print("BOT:", bot.greet())
        while not bot.done:
            try:
                line = input("YOU: ")
            except EOFError:
                break
            print("BOT:", bot.reply(line))
