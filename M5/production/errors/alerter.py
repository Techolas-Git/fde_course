"""One useful alert per incident, not 200 (the Python twin of the n8n error workflow).

An *incident* is "the same thing failing in the same place": (workflow, error kind).
  - The first failure of an incident posts one alert: what failed, how many leads are waiting, what to check, a link.
  - Further failures in the same incident only increase a counter (no new message).
  - When the thing works again, `resolve()` posts one "recovered" message with the total.
  - If an incident is still open after `remind_after` seconds, one reminder goes out (so it isn't forgotten).
"""
import time


class Alerter:
    def __init__(self, post, remind_after=1800, clock=time.time):
        self.post = post            # function(text) that sends the alert (Slack, or email if Slack is down)
        self.remind_after = remind_after
        self.clock = clock
        self.open = {}              # (workflow, kind) -> {"first": t, "count": n, "reminded": bool}
        self.sent = 0

    def failure(self, workflow, kind, detail, check, link=""):
        key = (workflow, kind)
        now = self.clock()
        inc = self.open.get(key)
        if inc is None:
            self.open[key] = {"first": now, "count": 1, "reminded": False}
            self._send(f"ALERT · {workflow} · {kind}\n{detail}\nCheck first: {check}" + (f"\n{link}" if link else ""))
            return True
        inc["count"] += 1
        if not inc["reminded"] and now - inc["first"] >= self.remind_after:
            inc["reminded"] = True
            self._send(f"STILL FAILING · {workflow} · {kind} · {inc['count']} failures in {int((now - inc['first']) // 60)} min")
            return True
        return False

    def resolve(self, workflow, kind):
        inc = self.open.pop((workflow, kind), None)
        if inc:
            secs = int(self.clock() - inc["first"])
            took = f"{secs // 60} min" if secs >= 60 else f"{secs} s"
            self._send(f"RECOVERED · {workflow} · {kind} · {inc['count']} failures grouped into this one incident (open {took})")

    def _send(self, text):
        self.sent += 1
        self.post(text)
