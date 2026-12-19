"""M7.10 · The three services of a voice pipeline: speech-to-text (STT), the model (LLM), text-to-speech (TTS).

    VOICE_SERVICE=course   (default) stand-ins: offline, free, repeatable. Timings are TYPICAL figures used to
                           teach the idea, not measurements. Measure your own with the real service.
    VOICE_SERVICE=sarvam   Sarvam AI (picked for the course, 17 Dec 2026: Malayalam and code-mixed speech, billed in
                           rupees, streaming). Needs SARVAM_API_KEY with a spending cap. EXPECTED · VERIFY in the dry run.

Prices checked 17 Dec 2026 (pay as you go): Sarvam speech-to-text Rs 0.49 per minute (billed per second);
text-to-speech Bulbul v4 Flash Rs 2.00 per 1,000 characters. Second option: Google Cloud Speech-to-Text (ml-IN),
US$0.016 per minute = about Rs 1.49 at Rs 93/US$. Re-check before teaching: prices and model names change.
"""
import base64
import json
import os
from dataclasses import dataclass
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "voice"
STT_RS_PER_MIN = 0.49
TTS_RS_PER_1K_CHARS = 2.00


@dataclass
class Timing:
    """Milliseconds. Course teaching figures (typical, not measured)."""
    end_of_speech_ms: int = 300        # silence we wait for before deciding the person has finished
    stt_stream_final_ms: int = 150     # streaming STT: the final words arrive soon after speech ends
    stt_batch_ms: int = 450            # batch STT: send the whole clip after speech ends, then wait
    llm_first_token_ms: int = 300
    llm_tokens_per_s: int = 40
    tts_first_audio_ms: int = 150      # streaming TTS: first audio of a sentence
    tts_whole_ms_per_char: float = 4   # batch TTS: make all the audio before playing any


def recordings():
    return json.loads((DATA / "recordings.json").read_text())["recordings"]


class CourseSTT:
    name = "course stand-in"

    def transcribe(self, recording_id=None, text=None, language="en-IN"):
        """Text mode: pass `text` (typed). Course set: pass a recording id -> the stand-in's (illustrative) result."""
        if text is not None:
            return text
        rec = next(r for r in recordings() if r["id"] == recording_id)
        return rec["stand_in_heard"]


class CourseTTS:
    name = "course stand-in"

    def speak(self, text, language="en-IN"):
        return {"audio": None, "chars": len(text), "note": "no audio in text mode: the browser page speaks it, or read it"}


class SarvamSTT:
    """Real speech-to-text. REST: up to 30 s of audio per request (longer -> batch API). VERIFY model name and fields."""
    name = "sarvam"
    URL = "https://api.sarvam.ai/speech-to-text"

    def __init__(self):
        self.key = os.environ["SARVAM_API_KEY"]
        self.model = os.getenv("SARVAM_STT_MODEL", "saaras:v3")      # docs list saaras:v3 / v4; check the current default
        self.mode = os.getenv("SARVAM_STT_MODE", "codemix")           # transcribe | codemix | translit | verbatim | translate

    def transcribe(self, recording_id=None, text=None, language="ml-IN", audio_path=None):
        import requests
        path = audio_path or DATA / "audio" / f"{recording_id}.wav"
        with open(path, "rb") as f:
            r = requests.post(self.URL, headers={"api-subscription-key": self.key},
                              data={"model": self.model, "mode": self.mode, "language_code": language},
                              files={"file": (Path(path).name, f, "audio/wav")}, timeout=30)
        r.raise_for_status()
        return r.json()["transcript"]


class SarvamTTS:
    name = "sarvam"
    URL = "https://api.sarvam.ai/text-to-speech"

    def __init__(self):
        self.key = os.environ["SARVAM_API_KEY"]
        self.model = os.getenv("SARVAM_TTS_MODEL", "bulbul:v3")

    def speak(self, text, language="ml-IN"):
        import requests
        r = requests.post(self.URL, headers={"api-subscription-key": self.key},
                          json={"text": text, "target_language_code": language, "model": self.model}, timeout=30)
        r.raise_for_status()
        audio = base64.b64decode(r.json()["audios"][0])
        return {"audio": audio, "chars": len(text)}


def get_services():
    if os.getenv("VOICE_SERVICE", "course") == "sarvam":
        return SarvamSTT(), SarvamTTS()
    return CourseSTT(), CourseTTS()


def rupees_per_turn(speech_seconds, reply_chars):
    return speech_seconds / 60 * STT_RS_PER_MIN + reply_chars / 1000 * TTS_RS_PER_1K_CHARS
