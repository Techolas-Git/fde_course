"""M8.08 demo: the gateway in the middle. Starts two course model 'providers' (A on 8101, B on 8102) as real
HTTP servers, then sends the HR assistant's prompts through the gateway.
    python3 gateway/demo_fallback.py
Real LiteLLM: same story with `litellm --config gateway/litellm_config.yaml` (VERIFY on a lab PC)."""
import os
import subprocess
import sys
import time

import httpx

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
os.environ.update(PROVIDER_A_URL="http://127.0.0.1:8101/v1", PROVIDER_A_KEY="course-key",
                  PROVIDER_B_URL="http://127.0.0.1:8102/v1", PROVIDER_B_KEY="course-key",
                  LITELLM_MASTER_KEY="course-master-change-me")
from gateway.router import Gateway, GatewayError, load_config  # noqa: E402
from hr_assistant.answer import SYSTEM  # noqa: E402
from hr_assistant.search import Index  # noqa: E402
from hr_assistant.corpus import load_chunks  # noqa: E402


def start(port):
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "gateway.course_model_server:app", "--port", str(port),
                          "--log-level", "warning"], cwd=ROOT, env={**os.environ, "COURSE_MODEL_KEY": "course-key"})
    for _ in range(50):
        try:
            httpx.get(f"http://127.0.0.1:{port}/health", timeout=0.5)
            return p
        except httpx.HTTPError:
            time.sleep(0.1)
    raise RuntimeError(f"server on {port} did not start")


def prompt(index, question, groups=("all",)):
    hits = index.search(question, list(groups), k=3)
    ctx = "\n".join(f"[{i}] {h['title']} v{h['version']}, {h['section']}: {h['text']}" for i, h in enumerate(hits, 1))
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {question}"}]


def show(label, out):
    g = out["_gateway"]
    text = out["choices"][0]["message"]["content"]
    print(f"{label:<36} {g['served_by']:<15} {g['ms']:>6.2f} ms  Rs {g['rupees']:.4f}  {text[:22]}")
    if g["tried"]:
        print(f"{'':<6}tried first: {'; '.join(g['tried'])}")


def main():
    a, b = start(8101), start(8102)
    index = Index(load_chunks())
    try:
        gw = Gateway(load_config(), spend_path=os.path.join(ROOT, "gateway", "spend.jsonl"))
        open(gw.spend_path, "w").close()
        app_key = gw.generate_key("hr-assistant", max_budget_rs=5.0, models=["hr-fast", "hr-smart"])
        tiny = gw.generate_key("intern-test", max_budget_rs=0.0005, models=["hr-fast"])
        q1 = prompt(index, "How many casual leave days do I get in a year?")
        q2 = prompt(index, "What is the hotel limit per night in a metro city?")
        print(f"{'1. Normal calls':<39}{'served by':<16}{'time':>9}  {'cost':<9}  answer")
        show("   hr-fast", gw.complete(app_key, "hr-fast", q1, cache_scope="shared"))
        show("   hr-fast, same question", gw.complete(app_key, "hr-fast", q1, cache_scope="shared"))
        show("   hr-smart (bigger model)", gw.complete(app_key, "hr-smart", q1))
        mine = prompt(index, "How many earned leave days can I carry forward?")
        show("   personal, scope user:anu", gw.complete(app_key, "hr-fast", mine, cache_scope="user:anu"))
        show("   same words, scope user:rahul", gw.complete(app_key, "hr-fast", mine, cache_scope="user:rahul"))
        print("2. Provider A goes down (we stop its server)")
        a.terminate(); a.wait()
        show("   hr-fast, a new question", gw.complete(app_key, "hr-fast", q2))
        show("   hr-fast again (A is cooling down)", gw.complete(app_key, "hr-fast", q2))
        show("   hr-smart (A only) -> fallback", gw.complete(app_key, "hr-smart", q2))
        print("3. A tiny budget on a test key")
        for i in range(4):
            try:
                show(f"   intern-test call {i + 1}", gw.complete(tiny, "hr-fast", q2))
            except GatewayError as e:
                print(f"   intern-test call {i + 1:<15} -> {e.status} {e}")
                break
        try:
            gw.complete(tiny, "hr-smart", q2)
        except GatewayError as e:
            print(f"   intern-test asks for hr-smart -> {e.status} {e}")
        print("4. Both providers down")
        b.terminate(); b.wait()
        for dep in gw.groups["hr-fast-backup"]:
            dep["cool_until"] = 0
        try:
            gw.complete(app_key, "hr-fast", prompt(index, "Can I carry forward earned leave?"))
        except GatewayError as e:
            print(f"   hr-fast -> {e.status} {str(e).replace('; ', chr(10) + '      ')}")
        spent = {r['alias']: round(r['spent_rs'], 6) for r in gw.keys.values()}
        print(f"Spend per key (Rs): {spent}")
        print(f"Spend log: gateway/spend.jsonl ({sum(1 for _ in open(gw.spend_path))} lines)")
    finally:
        for p in (a, b):
            if p.poll() is None:
                p.terminate()


if __name__ == "__main__":
    main()
