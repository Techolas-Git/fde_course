"""Ex 9 · A button click that updates a record and edits the message.
Start the practice server, post an alert (python -m slack.post_alert), then:
    python -m exercises.ex09_click_handler          # serves http://localhost:8022/slack/actions
    python -m tools.click_button --url http://localhost:8022/slack/actions --ts <ts> --deal <deal id>"""
import json, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from common.env import load_env, need
load_env()
from webhooks.signing import verify_slack


def handle_click(payload):
    # TODO 1: read action_id, deal id (value), user name, channel id and message ts from the payload
    # TODO 2: mark_contacted -> move the deal to the "Contacted" stage (look the id up with hs.deal_stages())
    # TODO 3: edit the Slack message: remove the buttons, add a context line "Marked contacted by <user>"
    pass


class H(BaseHTTPRequestHandler):
    def do_POST(self):
        raw = self.rfile.read(int(self.headers["Content-Length"]))
        # TODO 4: verify the Slack signature; on failure reply 401 and stop
        # TODO 5: reply 200 FIRST, then run handle_click in a thread
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8022), H).serve_forever()
