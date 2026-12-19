"""M7.10 · One voice turn, stage by stage: when does the caller hear the first word?

    python3 voice/pipeline.py              # wait-for-everything vs streaming, with a latency log
    python3 voice/pipeline.py budget       # the same turn checked against a 1-second budget

Pipeline: speech -> [end of speech] -> STT -> LLM -> TTS -> the caller hears audio.
The clock here is SIMULATED with the course teaching timings (voice/services.py Timing), so runs are repeatable.
What matters is the SHAPE: in the wait-for-everything version every stage waits for the one before to finish;
in the streaming version the first sentence is spoken while the model is still writing the second.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from voice.services import Timing        # noqa: E402

REPLY = ("Sure, a table for four on Saturday at 8 pm. Shall I book it under your name? "
         "You can also say change to move the time.")


def tokens_of(text):
    return max(1, round(len(text) / 4))


def first_sentence(text):
    return re.split(r"(?<=[.?!])\s+", text)[0]


def run_turn(reply=REPLY, streaming=True, t=None):
    """Return the latency log: [(stage, starts_ms, ends_ms)], times from the moment the caller stops speaking."""
    t = t or Timing()
    log = [("end of speech (silence)", 0, t.end_of_speech_ms)]
    now = t.end_of_speech_ms
    if streaming:
        log.append(("STT final words (streaming)", now, now + t.stt_stream_final_ms))
        now += t.stt_stream_final_ms
        first = first_sentence(reply)
        llm_first = now + t.llm_first_token_ms + tokens_of(first) * 1000 // t.llm_tokens_per_s
        log.append(("LLM writes 1st sentence", now, llm_first))
        log.append(("TTS 1st audio (streaming)", llm_first, llm_first + t.tts_first_audio_ms))
        log.append(("LLM writes the rest (while speaking)", llm_first, now + t.llm_first_token_ms + tokens_of(reply) * 1000 // t.llm_tokens_per_s))
    else:
        log.append(("STT whole clip (batch)", now, now + t.stt_batch_ms))
        now += t.stt_batch_ms
        llm_done = now + t.llm_first_token_ms + tokens_of(reply) * 1000 // t.llm_tokens_per_s
        log.append(("LLM writes the whole reply", now, llm_done))
        tts_done = llm_done + int(len(reply) * t.tts_whole_ms_per_char)
        log.append(("TTS makes all the audio", llm_done, tts_done))
    return log


def first_audio_ms(log):
    return next(end for stage, _, end in log if stage.startswith("TTS"))


def show(log, title):
    print(title)
    for stage, a, b in log:
        bar = " " * (a // 50) + "#" * max(1, (b - a) // 50)
        print(f"  {stage:<38} {a:>5}-{b:<5} ms  {bar}")
    print(f"  -> the caller hears the first word after {first_audio_ms(log) / 1000:.2f} s\n")


BUDGET_MS = {"end of speech": 300, "STT": 150, "LLM 1st sentence": 400, "TTS 1st audio": 150}


def check_budget(log, budget=BUDGET_MS):
    """Measured ms per stage vs the budget. Returns rows (stage, budget, measured, ok)."""
    got = {"end of speech": log[0][2] - log[0][1], "STT": log[1][2] - log[1][1],
           "LLM 1st sentence": log[2][2] - log[2][1], "TTS 1st audio": log[3][2] - log[3][1]}
    return [(k, budget[k], got[k], got[k] <= budget[k]) for k in budget]


if __name__ == "__main__":
    if sys.argv[1:] == ["budget"]:
        rows = check_budget(run_turn(streaming=True))
        print(f"{'stage':<18}{'budget':>8}{'measured':>10}")
        for k, b, m, ok in rows:
            print(f"{k:<18}{b:>6} ms{m:>7} ms  {'ok' if ok else 'OVER'}")
        print(f"{'total':<18}{sum(r[1] for r in rows):>6} ms{sum(r[2] for r in rows):>7} ms")
        slow = max(rows, key=lambda r: r[2])
        print(f"slowest stage: {slow[0]} ({slow[2]} ms)")
    else:
        a = run_turn(streaming=False)
        b = run_turn(streaming=True)
        show(a, "WAIT FOR EVERYTHING (batch STT, whole reply, then all the audio):")
        show(b, "STREAM EVERY STAGE (streaming STT, speak sentence 1 while the model writes sentence 2):")
        print(f"streaming starts speaking {first_audio_ms(a) / first_audio_ms(b):.1f}x sooner. Same words, same cost.")
