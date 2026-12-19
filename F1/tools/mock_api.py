"""Offline mock of the three web APIs used in F1.16–F1.20 (standard library only).

Use it when the classroom internet is down, or to practise without hitting the real services.
It copies the shape of the real responses:
  - Open-Meteo geocoding   GET /v1/search?name=Kochi&count=1&countryCode=IN
  - Open-Meteo forecast    GET /v1/forecast?latitude=..&longitude=..&current=..&daily=..
  - Frankfurter rates      GET /v1/latest?base=USD&symbols=INR,EUR
  - Telegram Bot API       POST /bot<TOKEN>/sendMessage   GET /bot<TOKEN>/getUpdates
Practice endpoints for the exercises:
  - GET /status/<code>      answers with that HTTP status code (200, 400, 401, 404, 429, 500 ...)
  - GET /flaky              fails with 503 every other call (for the retry exercise)
  - GET /secure/quote       needs the header  X-API-Key: demo-key-123

Run it:      python3 tools/mock_api.py            (listens on http://localhost:8000)
Slow it down (to see why async helps):   MOCK_DELAY=1 python3 tools/mock_api.py
Then point your .env at it:
  WEATHER_URL=http://localhost:8000   GEO_URL=http://localhost:8000
  FX_URL=http://localhost:8000        TELEGRAM_URL=http://localhost:8000
"""
import json, os, re, time, datetime, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

PORT = int(os.environ.get("MOCK_PORT", 8000))
DELAY = float(os.environ.get("MOCK_DELAY", 0))           # seconds added to weather, geocoding and rates calls
USD_INR = float(os.environ.get("MOCK_USD_INR", 89.37))   # change it to make the demo alert fire
CHATS = {int(c) for c in os.environ.get("MOCK_CHATS", "123456789,987654321,555000111").split(",")}
NAMES = {123456789: "Anjali", 987654321: "Rahul", 555000111: "Fathima"}

# name, latitude, longitude, country code, country, state, population, timezone, (now °C, humidity, code, wind)
CITIES = [
    ("Kochi", 9.93988, 76.26022, "IN", "India", "Kerala", 633553, "Asia/Kolkata", (29.4, 78, 2, 11.2)),
    ("Kochi", 20.18693, 78.45592, "IN", "India", "Maharashtra", None, "Asia/Kolkata", (27.1, 52, 0, 8.0)),
    ("Kochi", 33.55, 133.53333, "JP", "Japan", "Kochi", 332059, "Asia/Tokyo", (12.3, 61, 1, 6.5)),
    ("Thiruvananthapuram", 8.4855, 76.94924, "IN", "India", "Kerala", 784153, "Asia/Kolkata", (30.2, 74, 61, 9.4)),
    ("Kozhikode", 11.24802, 75.7804, "IN", "India", "Kerala", 550440, "Asia/Kolkata", (28.8, 80, 63, 10.1)),
    ("Thrissur", 10.51667, 76.21667, "IN", "India", "Kerala", 315596, "Asia/Kolkata", (29.0, 76, 3, 7.7)),
    ("Kannur", 11.8689, 75.35546, "IN", "India", "Kerala", 232486, "Asia/Kolkata", (28.6, 79, 80, 12.4)),
    ("Kottayam", 9.58692, 76.52132, "IN", "India", "Kerala", 172878, "Asia/Kolkata", (29.7, 77, 61, 6.1)),
    ("Palakkad", 10.77319, 76.65366, "IN", "India", "Kerala", 130767, "Asia/Kolkata", (31.4, 58, 1, 14.8)),
    ("Chennai", 13.08784, 80.27847, "IN", "India", "Tamil Nadu", 4681087, "Asia/Kolkata", (30.9, 70, 3, 15.6)),
    ("Bengaluru", 12.97194, 77.59369, "IN", "India", "Karnataka", 5104047, "Asia/Kolkata", (24.6, 62, 2, 9.0)),
    ("Mumbai", 19.07283, 72.88261, "IN", "India", "Maharashtra", 12691836, "Asia/Kolkata", (31.8, 66, 1, 13.3)),
    ("New Delhi", 28.63576, 77.22445, "IN", "India", "Delhi", 317797, "Asia/Kolkata", (19.5, 48, 45, 5.2)),
    ("Dubai", 25.07725, 55.30927, "AE", "United Arab Emirates", "Dubai", 3790000, "Asia/Dubai", (27.9, 55, 0, 16.0)),
]
# daily forecast per city: (max, min, rain chance %, weather code) for 3 days
DAILY = {
    "Kochi/Kerala": [(31.2, 24.8, 72, 63), (30.6, 24.5, 85, 65), (31.8, 25.1, 40, 3)],
    "Thiruvananthapuram/Kerala": [(31.9, 25.0, 64, 61), (32.3, 25.2, 35, 2), (32.0, 24.9, 20, 1)],
    "Kozhikode/Kerala": [(31.0, 24.2, 78, 63), (30.4, 24.0, 90, 65), (30.8, 24.3, 55, 61)],
    "Palakkad/Kerala": [(35.6, 23.1, 10, 1), (36.2, 23.4, 5, 0), (35.1, 23.0, 15, 2)],
    "Chennai/Tamil Nadu": [(32.4, 25.6, 45, 3), (31.8, 25.2, 70, 61), (32.0, 25.4, 30, 2)],
    "New Delhi/Delhi": [(23.1, 9.8, 0, 45), (24.0, 10.2, 0, 1), (24.6, 10.5, 0, 0)],
}
FX_PER_USD = {"USD": 1.0, "INR": USD_INR, "EUR": 0.8612, "GBP": 0.7528, "SGD": 1.2981, "JPY": 155.24,
              "AUD": 1.5317, "CAD": 1.4012, "CHF": 0.8045, "CNY": 7.1093}

_lock = threading.Lock()
_counter = {"flaky": 0, "msg": 1000}


def _key(c):
    return f"{c[0]}/{c[5]}"


def _geocode(q):
    name = (q.get("name") or [""])[0].strip().lower()
    count = int((q.get("count") or ["10"])[0])
    cc = (q.get("countryCode") or [None])[0]
    hits = [c for c in CITIES if c[0].lower().startswith(name) and len(name) >= 2 and (cc is None or c[3] == cc.upper())]
    # the real API ranks big places first: that's why "Kochi" without countryCode=IN gives Kochi, Japan
    # (Open-Meteo puts admin seats, feature code PPLA, ahead of ordinary towns, PPL)
    fcode = lambda c: "PPLA" if (c[3], c[0]) in {("JP", "Kochi"), ("IN", "Thiruvananthapuram"), ("IN", "Chennai"), ("IN", "Bengaluru"), ("IN", "Mumbai"), ("IN", "New Delhi")} else "PPL"
    if cc is None:
        hits.sort(key=lambda c: (fcode(c) != "PPLA", -(c[6] or 0)))
    body = {"generationtime_ms": 0.21}
    if hits:
        body = {"results": [dict({"id": 1270000 + i, "name": c[0], "latitude": c[1], "longitude": c[2], "feature_code": fcode(c), "country_code": c[3],
                                  "timezone": c[7], "country": c[4], "admin1": c[5]}, **({"population": c[6]} if c[6] else {}))
                            for i, c in enumerate(hits[:count])], "generationtime_ms": 0.17}
    return 200, body


def _forecast(q):
    try:
        lat = float(q["latitude"][0]); lon = float(q["longitude"][0])
    except (KeyError, ValueError):
        return 400, {"error": True, "reason": "Parameter 'latitude' and 'longitude' must have the same number of elements"}
    if not (-90 <= lat <= 90):
        return 400, {"error": True, "reason": f"Latitude must be in range of -90 to 90°. Given: {lat}."}
    c = min(CITIES, key=lambda c: (c[1] - lat) ** 2 + (c[2] - lon) ** 2)
    days = int((q.get("forecast_days") or ["7"])[0])
    today = datetime.date.today()
    body = {"latitude": round(lat, 4), "longitude": round(lon, 4), "generationtime_ms": 0.06, "utc_offset_seconds": 19800,
            "timezone": "Asia/Kolkata", "timezone_abbreviation": "GMT+5:30", "elevation": 9.0}
    cur = [v for v in ",".join(q.get("current", [])).split(",") if v]
    if cur:
        t, h, code, wind = c[8]
        vals = {"temperature_2m": t, "relative_humidity_2m": h, "weather_code": code, "wind_speed_10m": wind,
                "precipitation": 0.4 if code >= 60 else 0.0}
        units = {"temperature_2m": "°C", "relative_humidity_2m": "%", "weather_code": "wmo code", "wind_speed_10m": "km/h", "precipitation": "mm"}
        body["current_units"] = {"time": "iso8601", "interval": "seconds", **{v: units.get(v, "") for v in cur}}
        body["current"] = {"time": datetime.datetime.now().strftime("%Y-%m-%dT%H:00"), "interval": 900, **{v: vals.get(v) for v in cur}}
    dly = [v for v in ",".join(q.get("daily", [])).split(",") if v]
    if dly:
        base = DAILY.get(_key(c)) or [(round(c[8][0] + 2, 1), round(c[8][0] - 5, 1), 20, 2)] * 3
        rows = (base * 6)[:days]
        cols = {"temperature_2m_max": [r[0] for r in rows], "temperature_2m_min": [r[1] for r in rows],
                "precipitation_probability_max": [r[2] for r in rows], "weather_code": [r[3] for r in rows]}
        units = {"temperature_2m_max": "°C", "temperature_2m_min": "°C", "precipitation_probability_max": "%", "weather_code": "wmo code"}
        body["daily_units"] = {"time": "iso8601", **{v: units.get(v, "") for v in dly}}
        body["daily"] = {"time": [(today + datetime.timedelta(days=i)).isoformat() for i in range(days)], **{v: cols.get(v) for v in dly}}
    return 200, body


def _latest(q):
    base = (q.get("base") or q.get("from") or ["EUR"])[0].upper()
    syms = (q.get("symbols") or q.get("to") or [",".join(FX_PER_USD)])[0].upper().split(",")
    if base not in FX_PER_USD or any(s not in FX_PER_USD for s in syms):
        return 404, {"message": "not found"}
    rates = {s: round(FX_PER_USD[s] / FX_PER_USD[base], 5 if FX_PER_USD[s] / FX_PER_USD[base] < 10 else 2)
             for s in sorted(syms) if s != base}
    return 200, {"amount": 1.0, "base": base, "date": datetime.date.today().isoformat(), "rates": rates}


class H(BaseHTTPRequestHandler):
    server_version = "MockAPI/1.0"

    def log_message(self, fmt, *a):
        print(f"[mock] {self.command} {self.path.split('?')[0]} -> {a[1] if len(a) > 1 else ''}", flush=True)

    def _send(self, code, body):
        data = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        if code == 429:
            self.send_header("Retry-After", "30")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlsplit(self.path)
        q = parse_qs(u.query)
        extra = float((q.get("delay") or [0])[0])
        p = u.path
        if p in ("/v1/search", "/v1/forecast", "/v1/latest"):
            time.sleep(DELAY + extra)
            fn = {"/v1/search": _geocode, "/v1/forecast": _forecast, "/v1/latest": _latest}[p]
            return self._send(*fn(q))
        m = re.fullmatch(r"/status/(\d{3})", p)
        if m:
            code = int(m.group(1))
            msgs = {200: "OK", 400: "Bad Request", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found",
                    429: "Too Many Requests", 500: "Internal Server Error", 503: "Service Unavailable"}
            return self._send(code, {"status": code, "message": msgs.get(code, "Status " + str(code))})
        if p == "/flaky":
            with _lock:
                _counter["flaky"] += 1
                n = _counter["flaky"]
            if n % 2 == 1:
                return self._send(503, {"message": "Service Unavailable, try again"})
            return self._send(200, {"message": "OK on attempt " + str(n), "attempt": n})
        if p == "/secure/quote":
            if self.headers.get("X-API-Key") != "demo-key-123":
                return self._send(401, {"message": "Missing or wrong API key"})
            return self._send(200, {"quote": "Make it work, make it right, make it fast.", "author": "Kent Beck"})
        if p == "/slow":
            time.sleep(float((q.get("seconds") or [1])[0]))
            return self._send(200, {"waited": float((q.get("seconds") or [1])[0])})
        m = re.fullmatch(r"/bot([^/]+)/getUpdates", p)
        if m:
            if not re.fullmatch(r"\d+:[A-Za-z0-9_-]{20,}", m.group(1)):
                return self._send(401, {"ok": False, "error_code": 401, "description": "Unauthorized"})
            ups = [{"update_id": 500000 + i, "message": {"message_id": i + 1, "from": {"id": cid, "is_bot": False, "first_name": NAMES.get(cid, "Learner")},
                    "chat": {"id": cid, "first_name": NAMES.get(cid, "Learner"), "type": "private"}, "date": 1764000000 + i, "text": "/start"}}
                   for i, cid in enumerate(sorted(CHATS))]
            return self._send(200, {"ok": True, "result": ups})
        return self._send(404, {"message": "not found"})

    def do_POST(self):
        p = urlsplit(self.path).path
        m = re.fullmatch(r"/bot([^/]+)/sendMessage", p)
        if not m:
            return self._send(404, {"ok": False, "error_code": 404, "description": "Not Found"})
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n).decode() if n else ""
        try:
            data = json.loads(raw) if raw.strip().startswith("{") else {k: v[0] for k, v in parse_qs(raw).items()}
        except ValueError:
            data = {}
        if not re.fullmatch(r"\d+:[A-Za-z0-9_-]{20,}", m.group(1)):
            return self._send(401, {"ok": False, "error_code": 401, "description": "Unauthorized"})
        try:
            cid = int(data.get("chat_id"))
        except (TypeError, ValueError):
            return self._send(400, {"ok": False, "error_code": 400, "description": "Bad Request: chat_id is empty"})
        if not data.get("text"):
            return self._send(400, {"ok": False, "error_code": 400, "description": "Bad Request: message text is empty"})
        if cid not in CHATS:
            return self._send(400, {"ok": False, "error_code": 400, "description": "Bad Request: chat not found"})
        with _lock:
            _counter["msg"] += 1
            mid = _counter["msg"]
        print(f"[mock] Telegram message to {NAMES.get(cid, cid)} ({cid}): {data['text']}", flush=True)
        return self._send(200, {"ok": True, "result": {"message_id": mid, "from": {"id": int(m.group(1).split(':')[0]), "is_bot": True,
                          "first_name": "Kochi Alerts", "username": "kochi_alerts_bot"}, "chat": {"id": cid, "first_name": NAMES.get(cid, "Learner"), "type": "private"},
                          "date": int(time.time()), "text": data["text"]}})


if __name__ == "__main__":
    print(f"Mock API on http://localhost:{PORT}  (delay {DELAY}s, USD->INR {USD_INR})  Ctrl+C to stop", flush=True)
    ThreadingHTTPServer.request_queue_size = 64   # let many requests arrive at once (async demo)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
