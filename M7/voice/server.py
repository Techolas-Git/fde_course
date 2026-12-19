"""M7.21 · The voice bot in the browser, with a delay log per stage.

    python3 voice/server.py            # then open http://localhost:8000   (localhost: the browser allows the mic)
    python3 voice/server.py demo       # no browser: 3 typed turns through the same code, with the delay log

Text mode (default, no key): type what you'd say; the browser speaks the reply with its own voice (speechSynthesis).
Speech mode: VOICE_SERVICE=sarvam + SARVAM_API_KEY (capped): hold the button and speak; the server sends the audio
to speech-to-text and returns the reply as audio. EXPECTED · VERIFY in the dry run (microphone, service, delays).
The page stops the bot's voice the moment you press the button again (barge-in) and speaks sentence by sentence.
"""
import base64
import json
import sys
import tempfile
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from voice.services import get_services                        # noqa: E402
from practice.voice_bot.my_voice_bot import VoiceBot             # noqa: E402

WEB = Path(__file__).resolve().parent / "web"
STT, TTS = get_services()
BOT = {"bot": VoiceBot()}


def turn(text=None, audio_b64=None):
    """One turn. Returns the reply and REAL measured milliseconds per stage."""
    ms, t0 = {}, time.perf_counter()
    if audio_b64 and STT.name != "course stand-in":
        with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
            f.write(base64.b64decode(audio_b64))
        text = STT.transcribe(audio_path=f.name, language="en-IN")
    elif audio_b64:
        return {"heard": "", "reply": "Text mode: type instead (no speech service set).", "ms": {}, "audio": None}
    ms["speech-to-text"] = (time.perf_counter() - t0) * 1000
    t1 = time.perf_counter()
    try:
        reply = BOT["bot"].reply(text or "")
    except NotImplementedError as e:
        reply = f"(bot not finished: {e})"
    ms["bot (model)"] = (time.perf_counter() - t1) * 1000
    t2 = time.perf_counter()
    spoken = TTS.speak(reply, language="en-IN")
    ms["text-to-speech"] = (time.perf_counter() - t2) * 1000
    audio = base64.b64encode(spoken["audio"]).decode() if spoken.get("audio") else None
    return {"heard": text, "reply": reply, "ms": {k: round(v, 1) for k, v in ms.items()}, "audio": audio,
            "done": BOT["bot"].done}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, kind="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            return self._send(200, (WEB / "index.html").read_bytes(), "text/html; charset=utf-8")
        if self.path == "/api/start":
            BOT["bot"] = VoiceBot()
            return self._send(200, {"reply": BOT["bot"].greet(), "service": STT.name})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/api/turn":
            return self._send(404, {"error": "not found"})
        n = int(self.headers.get("Content-Length", 0))
        if n > 5_000_000:
            return self._send(413, {"error": "audio too long: keep a turn under 30 s"})
        body = json.loads(self.rfile.read(n) or b"{}")
        self._send(200, turn(body.get("text"), body.get("audio")))


if __name__ == "__main__":
    if sys.argv[1:] == ["demo"]:
        print("BOT:", BOT["bot"].greet())
        for line in ("saturday at 8 pm", "for four people", "yes"):
            r = turn(line)
            print(f"YOU: {line}\nBOT: {r['reply']}\n     delays (ms): {r['ms']}")
    else:
        print("Open http://localhost:8000  (Ctrl+C to stop). Service:", STT.name)
        ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
