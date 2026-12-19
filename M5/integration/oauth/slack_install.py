"""Install your Slack app with OAuth 2.0 (authorization code flow), the way a client's workspace would.

    python -m oauth.slack_install          # then open http://localhost:3000/install in a browser

Steps you will see:
  1. /install sends you to Slack's consent screen with client_id, scope, redirect_uri and a random state
  2. you click Allow; Slack sends your browser back to redirect_uri with ?code=...&state=...
  3. we check state, then swap the one-time code (plus client secret) for a bot token, server to server
  4. the token is saved to .tokens.json (chmod 600) — never printed in full, never committed
"""
import os, secrets, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import httpx
from common.env import load_env, need, mask
load_env()
from oauth import token_store

SCOPES = "chat:write"  # least privilege: post and edit our own messages in channels the bot is invited to
CLIENT_ID = os.environ.get("SLACK_CLIENT_ID", "")
REDIRECT_URI = os.environ.get("SLACK_REDIRECT_URI", "http://localhost:3000/slack/oauth/callback")
AUTH_BASE = os.environ.get("SLACK_OAUTH_BASE", "https://slack.com/oauth").rstrip("/")
API_BASE = os.environ.get("SLACK_API_BASE", "https://slack.com/api").rstrip("/")
STATES = set()
DONE = threading.Event()


def authorize_url():
    state = secrets.token_urlsafe(16)  # protects against forged callbacks (CSRF)
    STATES.add(state)
    q = {"client_id": need("SLACK_CLIENT_ID"), "scope": SCOPES, "redirect_uri": REDIRECT_URI, "state": state}
    return f"{AUTH_BASE}/v2/authorize?" + urllib.parse.urlencode(q)


def exchange(code):
    r = httpx.post(f"{API_BASE}/oauth.v2.access", data={
        "client_id": need("SLACK_CLIENT_ID"), "client_secret": need("SLACK_CLIENT_SECRET"),
        "code": code, "redirect_uri": REDIRECT_URI})
    return r.json()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, code, html, location=None):
        self.send_response(code)
        if location:
            self.send_header("Location", location)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode())

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == "/install":
            url = authorize_url()
            print("1 redirect to Slack:", url.replace(CLIENT_ID, CLIENT_ID[:4] + "…"))
            return self.reply(302, "", url)
        if u.path == "/slack/oauth/callback":
            if q.get("error"):
                print("2 user cancelled:", q["error"])
                return self.reply(400, "Install cancelled.")
            if q.get("state") not in STATES:
                print("2 REJECTED: unknown state")
                return self.reply(400, "Bad state.")
            STATES.discard(q["state"])
            print("2 callback with code", q["code"][:9] + "…", "and a state we issued")
            data = exchange(q["code"])
            if not data.get("ok"):
                print("3 exchange failed:", data.get("error"))
                return self.reply(400, f"Exchange failed: {data.get('error')}")
            token_store.save(data)
            print("3 got", data["token_type"], "token", mask(data["access_token"]), "scope:", data["scope"],
                  "team:", data["team"]["name"], "| refresh token:", "yes" if data.get("refresh_token") else "no (rotation off)")
            print("4 saved to", token_store.PATH.name, "(chmod 600)")
            DONE.set()
            return self.reply(200, "<h2>Installed. You can close this tab.</h2>")
        self.reply(404, "Not found")


def serve(port=3000):
    srv = HTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    import sys
    srv = serve()
    print("open http://localhost:3000/install")
    if "--auto" in sys.argv:  # practice server only: act as the browser and follow the redirects
        httpx.get("http://localhost:3000/install", follow_redirects=True)
    DONE.wait()
    srv.shutdown()
