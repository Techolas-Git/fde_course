"""M7.10 · How well does speech-to-text hear English, Malayalam and Manglish, quiet and noisy?

    python3 voice/stt_compare.py                       # the course set with the STAND-IN results (illustrative)
    VOICE_SERVICE=sarvam python3 voice/stt_compare.py  # a real service on the recorded audio (VERIFY)

The stand-in results were written by the course team to show typical problems; they are NOT measurements.
The point of the lab is the method: same recordings, same scoring (WER + key details), then decide.
"""
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from voice.services import get_services, recordings     # noqa: E402
from voice.wer import wer, details_ok, key_details        # noqa: E402


def compare(stt=None):
    stt = stt or get_services()[0]
    rows = []
    for r in recordings():
        heard = stt.transcribe(recording_id=r["id"], language="ml-IN" if r["language"] != "en" else "en-IN")
        rows.append({**r, "heard": heard, "wer": wer(r["reference"], heard),
                     "details_ok": details_ok(r["reference"], heard) if key_details(r["reference"]) else None})
    return stt.name, rows


if __name__ == "__main__":
    name, rows = compare()
    print(f"service: {name}\n")
    for r in rows:
        d = "-" if r["details_ok"] is None else ("ok" if r["details_ok"] else "WRONG")
        print(f"{r['id']} {r['language']:<9} {r['noise']:<8} WER {r['wer']:>4.0%}  numbers/days {d:<5}  heard: {r['heard']}")
    by = defaultdict(list)
    for r in rows:
        by[r["language"]].append(r["wer"])
    print("\naverage WER: " + " · ".join(f"{k} {sum(v) / len(v):.0%}" for k, v in by.items()))
    print("Plan for it: confirm every number out loud; offer 'press 1 / say yes'; hand over to a person after 2 misses.")
