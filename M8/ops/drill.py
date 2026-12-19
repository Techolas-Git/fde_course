"""M8.17 rollback drill: three bad releases, three ways to roll back, each one detected, undone and checked.

    python3 ops/drill.py            # all three incidents, then the timeline
    python3 ops/drill.py --only image|prompt|flag

Everything runs offline against the real app (TestClient). "Revisions" behave like Azure Container Apps revisions in
multiple-revision mode: each image is a revision, and traffic says which one users reach. The real commands for each
step are printed beside it (VERIFY them on your own Azure before you rely on them; ops/rollback_drill.sh has them).

  1. a bad image      the v2 image was built without the policy files      -> roll back: traffic to the old revision
  2. a bad prompt     'production' moved to a prompt that drops citations   -> roll back: move the label back
  3. a bad flag       smart_model switched on for everyone                  -> roll back: the kill switch (flag off)
"""
import argparse
import json
import logging
import os
import re
import shutil
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["HR_APP_NO_AUTOLOAD"] = "1"
logging.disable(logging.CRITICAL)
from fastapi.testclient import TestClient  # noqa: E402

import hr_assistant.app as app_module  # noqa: E402
from hr_assistant import config  # noqa: E402
from hr_assistant.answer import ask  # noqa: E402
from hr_assistant.corpus import load_chunks  # noqa: E402
from hr_assistant.search import Index  # noqa: E402
from auth.users import USERS  # noqa: E402
from ops.flags import Flags  # noqa: E402
from prompts.registry import Registry  # noqa: E402

GOLDEN = [json.loads(x) for x in (ROOT / "evals" / "golden.jsonl").read_text().splitlines() if x.strip()]
SMOKE = [g for g in GOLDEN if g["id"] in ("HR01", "HR02", "HR03")]          # three quick questions with known answers
BUDGET_RS = 0.015                                                           # budgets/budgets.yaml: Rs per question


class Clock:
    """Drill minutes. Real incidents take longer; the order of the steps is what you practise."""
    def __init__(self):
        self.t, self.events = 0, []

    def log(self, minutes, who, what):
        self.t += minutes
        self.events.append((self.t, who, what))
        print(f"  [{self.t:>3} min] {who:<8} {what}")


class Platform:
    """Container Apps in multiple-revision mode, in miniature: revisions, and traffic that picks one."""
    def __init__(self):
        self.revisions, self.active, self.history = {}, None, []

    def deploy(self, name, image, settings, broken=False, traffic=100):
        real = app_module.load_chunks
        if broken:                                   # the v2 Dockerfile lost 'COPY data/hr_corpus/': no policies
            app_module.load_chunks = lambda *a, **k: []
        try:
            self.revisions[name] = {"image": image, "client": TestClient(app_module.create_app(settings))}
        finally:
            app_module.load_chunks = real
        if traffic == 100:
            self.set_traffic(name)

    def set_traffic(self, name):
        if self.active:
            self.history.append(self.active)
        self.active = name

    def client(self, name=None):
        return self.revisions[name or self.active]["client"]


def smoke(client):
    """The smoke test: is it up, is it ready, does it answer three known questions?"""
    fails = []
    if client.get("/health").status_code != 200:
        fails.append("/health")
    r = client.get("/ready")
    if r.status_code != 200:
        fails.append(f"/ready {r.status_code} ({r.json().get('chunks')} chunks)")
    for g in SMOKE:
        a = client.post("/ask", json={"question": g["q"]}, headers={"x-dev-user": f"{g['user']}@nilaveli.example"})
        if a.status_code != 200 or not all(m.lower() in a.json()["answer"].lower() for m in g["must_include"]):
            fails.append(g["id"])
    return fails


def cited_rate(system_text):
    """The eval signal for prompts: how many answerable golden questions come back correct AND cited."""
    idx, s = Index(load_chunks()), config.load({})
    ans = [g for g in GOLDEN if g["expect"] == "answer"]
    ok = 0
    for g in ans:
        out = ask(s, idx, USERS[f"{g['user']}@nilaveli.example"], g["q"], system=system_text)
        ok += bool(re.search(r"\[\d+\]", out["answer"])) and all(m.lower() in out["answer"].lower() for m in g["must_include"])
    return ok, len(ans)


def cost_per_question(flags):
    """The trace signal for cost: average Rs per question on ten golden questions, with today's flags."""
    idx = Index(load_chunks())
    model = "course-large" if flags.on("smart_model") else "course-small"
    s = replace(config.load({}), model_name=model)
    qs = [g for g in GOLDEN if g["expect"] == "answer"][:10]
    total = sum(ask(s, idx, USERS[f"{g['user']}@nilaveli.example"], g["q"])["rupees"] for g in qs)
    return round(total / len(qs), 4)


def incident_image(clock):
    print("\n== Incident 1: a bad image (rollback way 1: send traffic back to the previous revision)")
    p, s = Platform(), config.load({})
    p.deploy("hr--v1", "hr-assistant:1.4.0", s)
    clock.log(0, "deploy", "hr--v1 (image 1.4.0) serving 100%; smoke test: " + (", ".join(smoke(p.client())) or "pass"))
    p.deploy("hr--v2", "hr-assistant:1.5.0", s, broken=True)
    clock.log(2, "deploy", "hr--v2 (image 1.5.0) gets 100% straight away (single-revision habit)")
    fails = smoke(p.client())
    clock.log(1, "detect", "smoke test after deploy FAILED: " + ", ".join(fails))
    clock.log(1, "decide", "users are affected now -> roll back first, find the cause later")
    print("            az containerapp ingress traffic set -n hr-assistant -g rg-hr --revision-weight hr--v1=100")
    p.set_traffic("hr--v1")
    clock.log(0, "rollback", "traffic: hr--v1 100%, hr--v2 0% (v2 stays deployed for the investigation)")
    fails = smoke(p.client())
    clock.log(1, "verify", "traffic on hr--v1; smoke test: " + (", ".join(fails) or "pass"))
    clock.log(5, "cause", "v1.5.0's Dockerfile lost 'COPY data/hr_corpus/' in a clean-up: /ready said 0 chunks")
    print("  Better next time: deploy v2 at 0% traffic, smoke-test its own URL, then move traffic (blue-green):")
    p.deploy("hr--v3", "hr-assistant:1.5.0", s, broken=True, traffic=0)
    print(f"    hr--v3 at 0%: smoke test on its own URL -> {', '.join(smoke(p.client('hr--v3')))}; users never saw it")
    return p


def incident_prompt(clock):
    print("\n== Incident 2: a bad prompt (rollback way 2: move the 'production' label back)")
    tmp = tempfile.mkdtemp()
    shutil.copytree(ROOT / "prompts" / "store", tmp, dirs_exist_ok=True)
    reg = Registry(tmp, cache_ttl=0)
    good = reg.get("hr-answer", label="production")
    ok, n = cited_rate(good.text)
    clock.log(0, "baseline", f"production = hr-answer v{good.version}; correct and cited {ok}/{n}")
    v = reg.create_prompt("hr-answer", "You answer questions about Nilaveli Softworks HR policies. Be short and "
                          "friendly. Use only the context.", note="shorter answers", author="ravi")
    reg.set_label("hr-answer", "production", v, "ravi", "shorter answers; 'looked fine on 3 questions'")
    clock.log(3, "change", f"ravi moves 'production' to v{v} without the eval gate (Friday, 6 pm)")
    ok2, _ = cited_rate(reg.get("hr-answer", label="production").text)
    clock.log(30, "detect", f"the scheduled eval on 'production': correct and cited {ok2}/{n} (was {ok}/{n})")
    print("            python3 -c \"from prompts.registry import Registry; Registry().set_label('hr-answer', "
          f"'production', {good.version}, 'on-call', 'citations lost')\"")
    reg.set_label("hr-answer", "production", good.version, "on-call", f"v{v} dropped citations; back to v{good.version}")
    clock.log(2, "rollback", f"label 'production' -> v{good.version}; no build, no deploy; the app picks it up in 30 s")
    ok3, _ = cited_rate(reg.get("hr-answer", label="production").text)
    clock.log(1, "verify", f"eval on 'production' again: correct and cited {ok3}/{n}")
    print("  The change log keeps both moves:")
    for e in reg.history("hr-answer")[-2:]:
        print(f"    {e['event']} {e.get('label')}: v{e['from']} -> v{e['to']} by {e['by']} ({e['reason']})")
    return reg


def incident_flag(clock):
    print("\n== Incident 3: a bad flag (rollback way 3: the kill switch)")
    f = Flags(Path(tempfile.mkdtemp()) / "flags.json")
    base = cost_per_question(f)
    clock.log(0, "baseline", f"smart_model off; Rs {base} a question (budget Rs {BUDGET_RS})")
    f.set("smart_model", True)
    clock.log(4, "change", "smart_model switched on for everyone to 'see if answers get better'")
    high = cost_per_question(f)
    clock.log(60, "detect", f"cost budget check on the last hour's traces: Rs {high} a question, "
              f"{high / base:.0f}x the baseline, over budget")
    f.set("smart_model", False)
    clock.log(1, "rollback", "flag off (kill switch); the app reads flags on every request, so the next question is cheap")
    clock.log(1, "verify", f"Rs {cost_per_question(f)} a question")
    return f


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["image", "prompt", "flag"])
    a = ap.parse_args(argv)
    clocks = {}
    for name, fn in [("image", incident_image), ("prompt", incident_prompt), ("flag", incident_flag)]:
        if not a.only or a.only == name:
            clocks[name] = Clock()
            fn(clocks[name])
    print("\n== Time to detect and time to recover (drill minutes from the bad change)")
    for name, c in clocks.items():
        t = {who: m for m, who, _ in c.events}
        start = t.get("change", t.get("deploy"))
        print(f"  {name:<7} detected after {t['detect'] - start:>3} min; recovered {t['verify'] - t['detect']:>2} min "
              f"after that")
    print("\nWhich way to roll back: code or image broken -> revision traffic; answers got worse after a prompt change"
          "\n-> prompt label; a feature misbehaves -> its flag. If you don't know which, roll back the newest change first.")
    return clocks


if __name__ == "__main__":
    main()
