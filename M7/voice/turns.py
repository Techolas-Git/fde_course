"""M7.10 · Turn-taking: when has the caller finished? What if they talk while the bot is talking?

    python3 voice/turns.py            # end-of-speech with short and long silence settings, then a barge-in

Audio arrives as 20 ms frames. We only look at loudness (energy 0-1) here; real systems use a voice activity
detector (VAD) model, but the rules are the same:
  end of speech  = speech, then silence for `silence_ms`. Too short cuts people off when they pause to think
                   ("for... four people"); too long makes every turn feel slow.
  barge-in       = the caller speaks while the bot is speaking, for at least `barge_ms` (so a cough doesn't count):
                   stop the audio at once, drop the unspoken rest of the reply, and listen.
"""
FRAME_MS = 20
SPEECH = 0.35        # energy above this = speech


def frames(pattern):
    """'S' = 20 ms of speech, '.' = 20 ms of silence. 'SSSS....' -> [0.8, 0.8, 0.8, 0.8, 0.05, ...]"""
    return [0.8 if c == "S" else 0.05 for c in pattern]


def end_of_speech(energies, silence_ms=300):
    """Index (ms) where we decide the turn is over, or None if it never ends."""
    need, quiet, heard = silence_ms // FRAME_MS, 0, False
    for i, e in enumerate(energies):
        if e > SPEECH:
            heard, quiet = True, 0
        elif heard:
            quiet += 1
            if quiet >= need:
                return (i + 1) * FRAME_MS
    return None


UNFINISHED = ("for", "and", "at", "the", "to", "on", "a", "my", "is", "um", "uh")


def smart_end_of_speech(energies, words_so_far, silence_ms=300, unfinished_ms=800):
    """Wait longer when the words so far look unfinished ('a table for...'). Real systems use a small
    end-of-turn model for this; the idea is the same: decide from the WORDS as well as the silence."""
    last = (words_so_far.lower().split() or [""])[-1]
    return end_of_speech(energies, unfinished_ms if last in UNFINISHED else silence_ms)


def play_with_barge_in(reply_sentences, caller_energies, barge_ms=200, ms_per_char=60):
    """The bot speaks the sentences; the caller's mic keeps listening. Returns what was spoken and when it stopped."""
    need, run, t, spoken = barge_ms // FRAME_MS, 0, 0, []
    timeline = []
    for s in reply_sentences:
        timeline.append((t, t + len(s) * ms_per_char, s))
        t += len(s) * ms_per_char
    for i, e in enumerate(caller_energies):
        run = run + 1 if e > SPEECH else 0
        if run >= need:
            stop = (i + 1) * FRAME_MS
            spoken = [s for a, b, s in timeline if a < stop]
            return {"stopped_at_ms": stop, "spoken": spoken, "dropped": [s for a, b, s in timeline if a >= stop],
                    "action": "stop audio, drop the rest, listen"}
    return {"stopped_at_ms": None, "spoken": reply_sentences, "dropped": [], "action": "finished"}


if __name__ == "__main__":
    caller = "SSSSSSSSSSSSSSSSSSSS" + "." * 20 + "SSSSSSSSSS" + "." * 40     # 'for...' (pause 400 ms) 'four people'
    for silence in (200, 300, 600):
        at = end_of_speech(frames(caller), silence)
        verdict = "cut off mid-sentence!" if at and at < 800 else "waited for the whole sentence"
        print(f"silence {silence} ms -> turn ends at {at} ms: {verdict}")
    at = smart_end_of_speech(frames(caller), "a table for")
    print(f"silence 300 ms + words 'a table for...' look unfinished -> wait 800 ms: turn ends at {at} ms")
    print()
    reply = ["Your table is booked for Saturday at 8 pm.", "We have parking at the back.", "Is there anything else?"]
    cough = "." * 60 + "SSS" + "." * 200                                 # 60 ms: not a barge-in
    talk = "." * 80 + "S" * 30 + "." * 100                               # caller says 'no, Sunday!' at 1.6 s
    for name, mic in (("a cough", cough), ("the caller talks", talk)):
        r = play_with_barge_in(reply, frames(mic))
        print(f"{name:<17} -> {r['action']}; spoken {len(r['spoken'])} of {len(reply)} sentences"
              + (f"; stopped at {r['stopped_at_ms']} ms" if r['stopped_at_ms'] else ""))
    print("\nAfter a barge-in the model must know what was REALLY heard: save only the spoken sentences in the history.")
