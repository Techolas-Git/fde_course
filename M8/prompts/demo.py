"""M8.09 demo: a prompt change through the registry, the eval gate, and a rollback with no deploy.
Works on a copy of prompts/store, so your store keeps only v1.     python3 prompts/demo.py"""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ["HR_APP_NO_AUTOLOAD"] = "1"
import logging  # noqa: E402
logging.disable(logging.INFO)
from fastapi.testclient import TestClient  # noqa: E402

from hr_assistant import config  # noqa: E402
from hr_assistant.app import create_app  # noqa: E402
from prompts.evaluate import evaluate, line  # noqa: E402
from prompts.registry import Registry  # noqa: E402

STORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "store")


def main():
    tmp = tempfile.mkdtemp()
    shutil.copytree(STORE, tmp, dirs_exist_ok=True)
    reg = Registry(tmp, cache_ttl=0)
    p1 = reg.get("hr-answer", label="production")
    print(f"production = hr-answer v{p1.version}: {p1.text[:60]}...")
    v1 = evaluate(p1.text)
    print(line(f"v{p1.version} (production)", v1))

    v2 = reg.create_prompt("hr-answer", "You are a friendly HR helper for Nilaveli Softworks. Keep answers short "
                           "and warm. Use only the numbered context.", note="friendlier tone (product team)",
                           author="divya", labels=["staging"])
    r2 = evaluate(reg.get("hr-answer", label="staging").text)
    print(line(f"v{v2} (staging)", r2), "<- citations lost")

    v3 = reg.create_prompt("hr-answer", "You are a friendly HR helper for Nilaveli Softworks. Keep answers short "
                           "and warm. Use ONLY the numbered context and cite every fact as [n]. If the context does "
                           "not answer the question, say you don't know and suggest HR.",
                           note="friendlier tone, citation rule kept", author="divya", labels=["staging"])
    r3 = evaluate(reg.get("hr-answer", label="staging").text)
    print(line(f"v{v3} (staging)", r3), "<- no regression")
    ok = r3["correct"] >= v1["correct"] and r3["cited"] >= v1["cited"] and r3["refused_right"] >= v1["refused_right"]
    if ok:
        reg.set_label("hr-answer", "production", v3, "lakshmi (HR head)", "evals equal to v1; tone approved")
    print("promote v3 to production:", ok)

    clock = Clock()
    app_reg = Registry(tmp, cache_ttl=30, clock=clock)          # the app's own copy, like a separate process
    c = TestClient(create_app(config.load({"PROMPT_LABEL": "production"}), prompt_registry=app_reg))

    def ask(when):
        r = c.post("/ask", json={"question": "How many casual leave days do I get in a year?"},
                   headers={"x-dev-user": "anu@nilaveli.example"}).json()
        print(f"  t={clock.t:>3.0f}s {r['prompt']}: {r['answer'][:26]}… ({when})")
    ask("after the promotion")
    print("A complaint: 'the new answers sound too casual for HR'. Roll back = move the label back to v1:")
    reg.set_label("hr-answer", "production", 1, "lakshmi (HR head)", "tone complaint; back to v1 while we review")
    clock.t += 5
    ask("v3 still cached for 30 s")
    clock.t += 30
    ask("no deploy, no restart")
    print("change log:")
    for e in reg.history("hr-answer"):
        if e["event"] == "create":
            print(f"  create v{e['version']} by {e['by']}: {e['note']}")
        else:
            print(f"  {e['label']}: {'v' + str(e['from']) if e['from'] else '(none)'} -> v{e['to']} by {e['by']}: {e['reason']}")
    shutil.rmtree(tmp)


class Clock:
    t = 0.0

    def __call__(self):
        return self.t


if __name__ == "__main__":
    main()
