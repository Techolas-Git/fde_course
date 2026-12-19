"""M8.08: the HR assistant talks to the gateway instead of a model. Only three settings change:
    MODEL_BASE_URL=http://gateway:4000/v1   MODEL_API_KEY=<a virtual key>   MODEL_NAME=hr-fast
Starts providers A and B and the gateway server (port 4000), makes a key with the master key, then asks."""
import os
import subprocess
import sys
import time

import httpx

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
os.environ["HR_APP_NO_AUTOLOAD"] = "1"
ENV = {**os.environ, "PROVIDER_A_URL": "http://127.0.0.1:8101/v1", "PROVIDER_A_KEY": "course-key",
       "PROVIDER_B_URL": "http://127.0.0.1:8102/v1", "PROVIDER_B_KEY": "course-key",
       "LITELLM_MASTER_KEY": "course-master-change-me", "COURSE_MODEL_KEY": "course-key"}


def start(module, port):
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", module, "--port", str(port), "--log-level", "warning"],
                         cwd=ROOT, env=ENV)
    for _ in range(80):
        try:
            httpx.get(f"http://127.0.0.1:{port}/health", timeout=0.5)
            return p
        except httpx.HTTPError:
            time.sleep(0.1)
    raise RuntimeError(module)


def main():
    procs = [start("gateway.course_model_server:app", 8101), start("gateway.course_model_server:app", 8102),
             start("gateway.gateway_server:app", 4000)]
    try:
        r = httpx.post("http://127.0.0.1:4000/key/generate", headers={"Authorization": "Bearer course-master-change-me"},
                       json={"key_alias": "hr-assistant-prod", "max_budget": 500, "models": ["hr-fast"]})
        print(f"POST /key/generate (master key)    -> {r.status_code} alias {r.json()['key_alias']}, "
              f"budget Rs {r.json()['max_budget']:g}, key sk-gw-…")
        key = r.json()["key"]
        r = httpx.post("http://127.0.0.1:4000/key/generate", json={"key_alias": "x", "max_budget": 1})
        print(f"POST /key/generate (no master key) -> {r.status_code} {r.json()['detail']}")
        from fastapi.testclient import TestClient
        from hr_assistant import config
        from hr_assistant.app import create_app
        s = config.load({"MODEL_BASE_URL": "http://127.0.0.1:4000/v1", "MODEL_API_KEY": key, "MODEL_NAME": "hr-fast"})
        c = TestClient(create_app(s))
        for q in ["How many casual leave days do I get in a year?", "What is the hotel limit per night in a metro city?"]:
            out = c.post("/ask", json={"question": q}, headers={"x-dev-user": "anu@nilaveli.example"}).json()
            print(f"anu: {q}\n  -> {out['answer']}")
        procs[0].terminate(); procs[0].wait()
        out = c.post("/ask", json={"question": "How many sick leave days do I get?"},
                     headers={"x-dev-user": "anu@nilaveli.example"}).json()
        print("provider A stopped. anu: How many sick leave days do I get?\n  ->", out["answer"])
        print("the app never knew: the gateway fell back to provider B (see gateway/spend.jsonl)")
    finally:
        for p in procs:
            if p.poll() is None:
                p.terminate()


if __name__ == "__main__":
    main()
