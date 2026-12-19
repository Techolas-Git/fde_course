"""M5 practice server: a small stand-in for the parts of the HubSpot CRM API, the Slack Web API
and the Telegram Bot API that M5.06–M5.10 use. Run it when you have no sandbox or no internet:

    python mock/mock_server.py                 # http://localhost:8020
    python mock/mock_server.py --burst 20 --window 2 --seed 250

Then point the scripts at it in .env:
    HUBSPOT_BASE=http://localhost:8020
    SLACK_API_BASE=http://localhost:8020/slack/api
    SLACK_OAUTH_BASE=http://localhost:8020/slack/oauth

It is NOT HubSpot or Slack. Shapes follow the real APIs closely enough to practise with, but
always re-test against your real sandbox before you call anything done.
"""
import argparse, json, threading, time, random, secrets, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOCK = threading.Lock()
STATE = {}
CFG = {"token": "demo-service-key", "burst": 100, "window": 10.0, "search_per_sec": 5,
       "slack_client_id": "1111.2222", "slack_client_secret": "demo-client-secret", "rotate": False}

STAGES = [  # internal id -> label (labels renamed in the UI; the ids never change)
    ("appointmentscheduled", "New enquiry"), ("qualifiedtobuy", "Contacted"),
    ("presentationscheduled", "Counselling booked"), ("decisionmakerboughtin", "Applied"),
    ("closedwon", "Enrolled"), ("closedlost", "Lost")]


def reset(seed=0, keep_tokens=False):
    with LOCK:
        tokens = STATE.get("slack", {}).get("tokens", {}) if keep_tokens else {}
        refresh = STATE.get("slack", {}).get("refresh", {}) if keep_tokens else {}
        STATE.clear()
        STATE.update({
            "next_id": 50001, "contacts": {}, "deals": {}, "assoc": [],
            "props": {"contacts": {"email": {"name": "email", "hasUniqueValue": True}, "firstname": {}, "lastname": {}, "phone": {}},
                      "deals": {"dealname": {}, "dealstage": {}, "pipeline": {}, "amount": {}}},
            "calls": [], "search_calls": [],
            "slack": {"codes": {}, "tokens": {}, "refresh": {}, "messages": [], "posts": []},
            "telegram": [],
        })
        STATE["slack"]["tokens"].update(tokens)
        STATE["slack"]["refresh"].update(refresh)
        for i in range(seed):
            cid = str(STATE["next_id"]); STATE["next_id"] += 1
            STATE["contacts"][cid] = {"id": cid, "properties": {"firstname": f"Test{i+1:03d}", "email": f"test{i+1:03d}@example.in",
                                       "phone_e164": f"+9190000{i+1:05d}"}, "createdAt": "2026-12-01T09:00:00Z"}


def now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())


class H(BaseHTTPRequestHandler):
    server_version = "M5Mock/1.0"

    def log_message(self, fmt, *a):
        pass

    # ── helpers ─────────────────────────────────────────────
    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def send(self, code, obj=None, headers=None):
        data = b"" if obj is None else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        for k, v in (headers or {}).items():
            self.send_header(k, str(v))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def hs_auth(self):
        if self.headers.get("Authorization", "") != f"Bearer {CFG['token']}":
            self.send(401, {"status": "error", "message": "Authentication credentials not found.", "category": "INVALID_AUTHENTICATION"})
            return False
        t = time.time()
        with LOCK:
            STATE["calls"] = [x for x in STATE["calls"] if t - x < CFG["window"]]
            if len(STATE["calls"]) >= CFG["burst"]:
                self.send(429, {"status": "error", "message": "You have reached your ten_secondly_rolling limit.",
                                "errorType": "RATE_LIMIT", "policyName": "TEN_SECONDLY_ROLLING"},
                          {"Retry-After": 1, "X-HubSpot-RateLimit-Remaining": 0})
                return False
            STATE["calls"].append(t)
        return True

    def rl_headers(self):
        return {"X-HubSpot-RateLimit-Max": CFG["burst"], "X-HubSpot-RateLimit-Remaining": max(0, CFG["burst"] - len(STATE["calls"]))}

    # ── routing ─────────────────────────────────────────────
    def do_GET(self): self.route("GET")
    def do_POST(self): self.route("POST")
    def do_PATCH(self): self.route("PATCH")
    def do_PUT(self): self.route("PUT")

    def route(self, m):
        u = urllib.parse.urlparse(self.path)
        p, q = u.path.rstrip("/"), dict(urllib.parse.parse_qsl(u.query))
        parts = p.strip("/").split("/")
        try:
            if p == "/_reset" and m == "POST":
                reset(int(q.get("seed", 0)), keep_tokens=q.get("all") != "1"); return self.send(200, {"ok": True})
            if p == "/_state":
                with LOCK:
                    return self.send(200, {"contacts": len(STATE["contacts"]), "deals": len(STATE["deals"]),
                                           "slack_messages": len(STATE["slack"]["messages"]), "telegram": len(STATE["telegram"])})
            if parts[0] == "crm":
                return self.crm(m, parts, q)
            if parts[0] == "slack":
                return self.slack(m, parts, q)
            if parts[0] == "telegram":
                return self.telegram(m, parts)
            self.send(404, {"message": "not found"})
        except Exception as e:  # keep the practice server alive
            self.send(500, {"status": "error", "message": f"mock error: {e}"})

    # ── HubSpot CRM ─────────────────────────────────────────
    def crm(self, m, parts, q):
        if not self.hs_auth():
            return
        # /crm/v3/properties/{object}
        if parts[1:3] == ["v3", "properties"] and m == "POST":
            obj = parts[3]; b = json.loads(self.body())
            with LOCK:
                if b["name"] in STATE["props"][obj]:
                    return self.send(409, {"status": "error", "message": f"Property named '{b['name']}' already exists.", "category": "OBJECT_ALREADY_EXISTS"})
                STATE["props"][obj][b["name"]] = b
            return self.send(201, {**b, "createdAt": now_iso()}, self.rl_headers())
        if parts[1:4] == ["v3", "pipelines", "deals"]:
            return self.send(200, {"results": [{"id": "default", "label": "Admissions", "stages": [
                {"id": i, "label": l, "displayOrder": n} for n, (i, l) in enumerate(STAGES)]}]})
        # /crm/v4/objects/deals/{id}/associations/default/contacts/{cid}
        if parts[1] == "v4" and m == "PUT":
            with LOCK:
                pair = (parts[4], parts[8])
                if pair not in STATE["assoc"]:
                    STATE["assoc"].append(pair)
            return self.send(200, {"status": "COMPLETE", "results": [{"from": {"id": parts[4]}, "to": {"id": parts[8]}}]})
        if parts[1:3] != ["v3", "objects"]:
            return self.send(404, {"message": "not found"})
        obj = parts[3]
        if obj not in ("contacts", "deals"):
            return self.send(404, {"message": f"object {obj} not in practice server"})
        store = STATE[obj]
        rest = parts[4:]
        if not rest and m == "POST":
            return self.create(obj, json.loads(self.body())["properties"])
        if not rest and m == "GET":
            limit = min(int(q.get("limit", 10)), 100)
            ids = sorted(store, key=int)
            after = q.get("after")
            start = ids.index(after) + 1 if after in ids else 0
            page = ids[start:start + limit]
            props = q.get("properties", "").split(",") if q.get("properties") else None
            res = {"results": [self.view(store[i], props) for i in page]}
            if start + limit < len(ids):
                res["paging"] = {"next": {"after": page[-1], "link": f"/crm/v3/objects/{obj}?after={page[-1]}&limit={limit}"}}
            return self.send(200, res, self.rl_headers())
        if rest == ["search"]:
            t = time.time()
            with LOCK:
                STATE["search_calls"] = [x for x in STATE["search_calls"] if t - x < 1]
                if len(STATE["search_calls"]) >= CFG["search_per_sec"]:
                    return self.send(429, {"status": "error", "message": "You have reached your secondly limit.", "errorType": "RATE_LIMIT"}, {"Retry-After": 1})
                STATE["search_calls"].append(t)
            b = json.loads(self.body() or b"{}")
            hits = []
            for rec in sorted(store.values(), key=lambda r: int(r["id"])):
                for g in b.get("filterGroups", [{"filters": []}]):
                    if all(self.match(rec, f) for f in g.get("filters", [])):
                        hits.append(rec); break
            limit = min(int(b.get("limit", 10)), 200)
            props = b.get("properties")
            return self.send(200, {"total": len(hits), "results": [self.view(r, props) for r in hits[:limit]]})
        if rest == ["batch", "upsert"]:
            out = []
            for item in json.loads(self.body())["inputs"]:
                idp, idv, props = item["idProperty"], item["id"], dict(item["properties"])
                if not STATE["props"][obj].get(idp, {}).get("hasUniqueValue"):
                    return self.send(400, {"status": "error", "message": f"Property '{idp}' is not a unique identifier property.", "category": "VALIDATION_ERROR"})
                props[idp] = idv
                with LOCK:
                    found = next((r for r in store.values() if r["properties"].get(idp) == idv), None)
                    if found:
                        found["properties"].update(props); found["updatedAt"] = now_iso()
                        out.append({**self.view(found), "new": False})
                    else:
                        rec = self.new_rec(obj, props)
                        out.append({**self.view(rec), "new": True})
            return self.send(200, {"status": "COMPLETE", "results": out}, self.rl_headers())
        rid = rest[0]
        if rid not in store:
            return self.send(404, {"status": "error", "message": f"Object not found.  objectId are usually numeric.", "category": "OBJECT_NOT_FOUND"})
        if m == "GET":
            props = q.get("properties", "").split(",") if q.get("properties") else None
            return self.send(200, self.view(store[rid], props))
        if m == "PATCH":
            props = json.loads(self.body())["properties"]
            err = self.unique_clash(obj, props, rid)
            if err:
                return self.send(409, err)
            if obj == "deals" and "dealstage" in props and props["dealstage"] not in dict(STAGES):
                return self.send(400, {"status": "error", "message": f"Property values were not valid: dealstage '{props['dealstage']}' is not a valid stage id", "category": "VALIDATION_ERROR"})
            with LOCK:
                store[rid]["properties"].update(props); store[rid]["updatedAt"] = now_iso()
            return self.send(200, self.view(store[rid]), self.rl_headers())
        self.send(405, {"message": "method not allowed"})

    def match(self, rec, f):
        v = rec["properties"].get(f["propertyName"])
        op = f.get("operator", "EQ")
        if op == "EQ":
            return v is not None and str(v).lower() == str(f["value"]).lower()
        if op == "HAS_PROPERTY":
            return v not in (None, "")
        if op == "CONTAINS_TOKEN":
            return v is not None and str(f["value"]).lower().strip("*") in str(v).lower()
        return False

    def unique_clash(self, obj, props, self_id=None):
        for name, meta in STATE["props"][obj].items():
            if meta.get("hasUniqueValue") and props.get(name):
                for r in STATE[obj].values():
                    if r["id"] != self_id and str(r["properties"].get(name, "")).lower() == str(props[name]).lower():
                        what = "Contact" if obj == "contacts" else "Object"
                        return {"status": "error", "message": f"{what} already exists. Existing ID: {r['id']}", "category": "CONFLICT"}
        return None

    def new_rec(self, obj, props):
        rid = str(STATE["next_id"]); STATE["next_id"] += 1
        rec = {"id": rid, "properties": dict(props), "createdAt": now_iso(), "updatedAt": now_iso()}
        if obj == "deals":
            rec["properties"].setdefault("pipeline", "default")
        STATE[obj][rid] = rec
        return rec

    def create(self, obj, props):
        err = self.unique_clash(obj, props)
        if err:
            return self.send(409, err)
        unknown = [k for k in props if k not in STATE["props"][obj]]
        if unknown:
            return self.send(400, {"status": "error", "message": f"Property values were not valid: Property \"{unknown[0]}\" does not exist", "category": "VALIDATION_ERROR"})
        if obj == "deals" and props.get("dealstage") and props["dealstage"] not in dict(STAGES):
            return self.send(400, {"status": "error", "message": f"Property values were not valid: dealstage '{props['dealstage']}' is not a valid stage id", "category": "VALIDATION_ERROR"})
        with LOCK:
            rec = self.new_rec(obj, props)
        return self.send(201, self.view(rec), self.rl_headers())

    def view(self, rec, props=None):
        p = rec["properties"] if not props else {k: rec["properties"].get(k) for k in props}
        return {"id": rec["id"], "properties": {**p, "hs_object_id": rec["id"]}, "createdAt": rec["createdAt"],
                "updatedAt": rec.get("updatedAt", rec["createdAt"]), "archived": False}

    # ── Slack ───────────────────────────────────────────────
    def slack(self, m, parts, q):
        sl = STATE["slack"]
        if parts[1:3] == ["oauth", "v2"] and parts[3] == "authorize":
            # The user would see Slack's consent screen here; the practice server clicks "Allow" for them.
            code = "demo-code-" + secrets.token_hex(4)
            sl["codes"][code] = {"scope": q.get("scope", ""), "redirect_uri": q.get("redirect_uri"), "t": time.time()}
            loc = q["redirect_uri"] + "?" + urllib.parse.urlencode({"code": code, "state": q.get("state", "")})
            self.send_response(302); self.send_header("Location", loc); self.send_header("Content-Length", "0"); self.end_headers(); return
        if parts[1] != "api":
            return self.send(404, {"ok": False, "error": "unknown_method"})
        method = parts[2]
        raw = self.body()
        ctype = self.headers.get("Content-Type", "")
        b = json.loads(raw) if "json" in ctype and raw else dict(urllib.parse.parse_qsl(raw.decode()))
        if method == "oauth.v2.access":
            if b.get("client_id") != CFG["slack_client_id"] or b.get("client_secret") != CFG["slack_client_secret"]:
                return self.send(200, {"ok": False, "error": "invalid_client_id" if b.get("client_id") != CFG["slack_client_id"] else "bad_client_secret"})
            if b.get("grant_type") == "refresh_token":
                old = sl["refresh"].pop(b.get("refresh_token"), None)
                if not old:
                    return self.send(200, {"ok": False, "error": "invalid_refresh_token"})
                return self.send(200, self.issue(old["scope"]))
            c = sl["codes"].pop(b.get("code"), None)
            if not c:
                return self.send(200, {"ok": False, "error": "invalid_code"})
            if c["redirect_uri"] != b.get("redirect_uri"):
                return self.send(200, {"ok": False, "error": "bad_redirect_uri"})
            return self.send(200, self.issue(c["scope"]))
        tok = self.headers.get("Authorization", "").replace("Bearer ", "") or b.get("token", "")
        info = sl["tokens"].get(tok)
        if not info:
            return self.send(200, {"ok": False, "error": "invalid_auth"})
        if info.get("expires") and time.time() > info["expires"]:
            return self.send(200, {"ok": False, "error": "token_expired"})
        if method == "auth.test":
            return self.send(200, {"ok": True, "team": "FDE M5 Practice", "user": "lead-alerts", "team_id": "T0M5PRAC", "bot_id": "B0M5BOT"})
        if method in ("chat.postMessage", "chat.update"):
            if "chat:write" not in info["scope"].split(","):
                return self.send(200, {"ok": False, "error": "missing_scope", "needed": "chat:write", "provided": info["scope"]})
            ch = b.get("channel")
            if not ch:
                return self.send(200, {"ok": False, "error": "channel_not_found"})
            t = time.time()
            with LOCK:
                recent = [x for x in sl["posts"] if x[0] == ch and t - x[1] < 1.0]
                if method == "chat.postMessage" and len(recent) >= 3:
                    return self.send(429, {"ok": False, "error": "ratelimited"}, {"Retry-After": 1})
                if method == "chat.postMessage":
                    sl["posts"].append((ch, t))
                    ts = f"{int(t)}.{len(sl['messages']) + 1:06d}"
                    msg = {"channel": ch, "ts": ts, "text": b.get("text", ""), "blocks": b.get("blocks", [])}
                    sl["messages"].append(msg)
                    return self.send(200, {"ok": True, "channel": ch, "ts": ts, "message": {"text": msg["text"], "ts": ts}})
                for msg in sl["messages"]:
                    if msg["channel"] == ch and msg["ts"] == b.get("ts"):
                        msg["text"] = b.get("text", msg["text"]); msg["blocks"] = b.get("blocks", msg["blocks"])
                        return self.send(200, {"ok": True, "channel": ch, "ts": msg["ts"], "text": msg["text"]})
            return self.send(200, {"ok": False, "error": "message_not_found"})
        if method == "_messages":
            return self.send(200, {"ok": True, "messages": sl["messages"]})
        self.send(200, {"ok": False, "error": "unknown_method"})

    def issue(self, scope):
        sl = STATE["slack"]
        tok = "xoxb-demo-" + secrets.token_hex(6)
        out = {"ok": True, "app_id": "A0M5APP", "authed_user": {"id": "U0TRAINER"}, "scope": scope, "token_type": "bot",
               "access_token": tok, "bot_user_id": "U0LEADBOT", "team": {"id": "T0M5PRAC", "name": "FDE M5 Practice"},
               "enterprise": None, "is_enterprise_install": False}
        info = {"scope": scope}
        if CFG["rotate"]:
            ref = "xoxe-1-demo-" + secrets.token_hex(6)
            sl["refresh"][ref] = {"scope": scope}
            out.update({"refresh_token": ref, "expires_in": int(CFG.get("ttl", 43200))})
            info["expires"] = time.time() + CFG.get("ttl", 43200)
        sl["tokens"][tok] = info
        return out

    # ── Telegram (replies to leads) ─────────────────────────
    def telegram(self, m, parts):
        b = json.loads(self.body() or b"{}")
        if parts[-1] == "sendMessage":
            STATE["telegram"].append(b)
            return self.send(200, {"ok": True, "result": {"message_id": len(STATE["telegram"]), "chat": {"id": b.get("chat_id")}, "text": b.get("text")}})
        self.send(200, {"ok": False, "description": "Not Found"})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8020)
    ap.add_argument("--burst", type=int, default=100, help="HubSpot requests allowed per window (real Free/Starter: 100 per 10 s)")
    ap.add_argument("--window", type=float, default=10.0)
    ap.add_argument("--seed", type=int, default=0, help="pre-load this many test contacts")
    ap.add_argument("--rotate", action="store_true", help="Slack token rotation: tokens expire, refresh tokens issued")
    ap.add_argument("--ttl", type=float, default=43200, help="seconds a rotated Slack token lives (real: 12 h)")
    a = ap.parse_args()
    CFG.update(burst=a.burst, window=a.window, rotate=a.rotate, ttl=a.ttl)
    reset(a.seed)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    print(f"practice server on http://localhost:{a.port}  (burst {a.burst}/{a.window:g}s, seed {a.seed}, rotate={a.rotate})", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
