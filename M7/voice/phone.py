"""M7.10 · What a voice agent on a PHONE line costs per minute in India (awareness: we don't build phone calls here).

    python3 voice/phone.py

A phone call adds a telephony provider (an Indian cloud-telephony company gives you a number and streams the call
audio to your server). Per-minute rates are quote-based; the figure below is an indicative range, checked 17 Dec 2026.
Rules to know before calling anyone: TRAI's rules on commercial calls and the do-not-disturb (DND) registry,
consent to record, and calling hours. Outbound sales calls by AI need the client's legal team.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.model import rupees            # noqa: E402
from voice.services import STT_RS_PER_MIN, TTS_RS_PER_1K_CHARS   # noqa: E402

TELEPHONY_RS_PER_MIN = (0.5, 1.5)     # indicative range for Indian cloud telephony, quote-based: ask the provider
BOT_TALK_SHARE = 0.4                  # the bot speaks about 40% of a minute
CHARS_PER_SECOND = 13                 # spoken text, roughly
TURNS_PER_MIN, TOKENS_IN_PER_TURN, TOKENS_OUT_PER_TURN = 6, 1500, 60


def per_minute():
    tts_chars = 60 * BOT_TALK_SHARE * CHARS_PER_SECOND
    parts = {"speech-to-text": STT_RS_PER_MIN,
             "text-to-speech": tts_chars / 1000 * TTS_RS_PER_1K_CHARS,
             "model (small)": rupees(TURNS_PER_MIN * TOKENS_IN_PER_TURN, TURNS_PER_MIN * TOKENS_OUT_PER_TURN)}
    return parts


if __name__ == "__main__":
    parts = per_minute()
    for k, v in parts.items():
        print(f"{k:<16} Rs {v:.2f} per minute")
    lo, hi = TELEPHONY_RS_PER_MIN
    print(f"{'telephony':<16} Rs {lo:.2f}-{hi:.2f} per minute (indicative)")
    base = sum(parts.values())
    print(f"{'total':<16} Rs {base + lo:.2f}-{base + hi:.2f} per minute")
    print(f"\n1,000 calls x 3 minutes = Rs {(base + lo) * 3000:,.0f}-{(base + hi) * 3000:,.0f} a month.")
    print("Compare an all-in voice-agent platform (one Indian provider listed 'from Rs 3 a minute', 17 Dec 2026).")
