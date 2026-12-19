"""M8.12 demo: trace the HR assistant, then go from a user's complaint to the trace to an eval case.

    python3 tracing/demo.py          # writes traces/demo.jsonl (open it with tracing/view.py afterwards)

The course model is made to act like a real one (COURSE_MODEL_DELAY: about 0.3 ms per input token and 15 ms per
output token), so the time bars mean something. All users and questions are course data.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["HR_APP_NO_AUTOLOAD"] = "1"
os.environ.setdefault("COURSE_MODEL_DELAY", "0.3,15")

from fastapi.testclient import TestClient  # noqa: E402

from hr_assistant import config  # noqa: E402
from hr_assistant.app import create_app  # noqa: E402
from tracing import CourseTracer, hash_user, load, root_of, set_client  # noqa: E402

TRACE = ROOT / "traces" / "demo.jsonl"
QUESTIONS = [
    ("anu", "How many casual leave days do I get in a year?"),
    ("rahul", "What is the salary band for L3?"),
    ("meera", "What is the hotel limit per night in a metro city?"),
    ("anu", "Is there period leave for women?"),
    ("anu", "My number is 98470 12345. Can HR call me about my leave balance?"),
    ("rahul", "How much is the on-call allowance for a weekend day?"),
    ("meera", "When is salary credited?"),
    ("anu", "How many days a week can I work from home?"),
    ("rahul", "What time does the shuttle leave Vyttila hub?"),
    ("anu", "What is the salary band for L3?"),
]


def run(*args):
    out = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)
    return out.stdout.strip()


def main():
    TRACE.parent.mkdir(exist_ok=True)
    TRACE.unlink(missing_ok=True)
    os.environ["TRACING"] = "jsonl"                      # so app code that calls get_client() gets the same tracer
    os.environ["TRACE_FILE"] = str(TRACE)
    set_client(CourseTracer(str(TRACE), seed="m8.12"))
    good = TestClient(create_app(config.load({})))
    for u, q in QUESTIONS:
        good.post("/ask", json={"question": q}, headers={"x-dev-user": f"{u}@nilaveli.example"})
    broken = TestClient(create_app(config.load({"MODEL_BASE_URL": "http://127.0.0.1:9/v1"})))   # model is down
    r = broken.post("/ask", json={"question": "Can I carry forward sick leave?"},
                    headers={"x-dev-user": "meera@nilaveli.example"})
    print(f"Sent {len(QUESTIONS) + 1} questions as 3 course users (the last one while the model was down: {r.status_code})\n")

    print("== 1. Every request, one line each (python3 tracing/view.py traces/demo.jsonl)")
    print(run("tracing/view.py", str(TRACE)))

    anu = hash_user("anu@nilaveli.example")
    print("\n== 2. The complaint (Meera, HR): 'Anu asked about period leave and was told something about probation.'")
    print(f"   Anu's id in traces is a hash: {anu}. Search her requests for 'period':")
    print(run("tracing/view.py", str(TRACE), "--user", anu, "--contains", "period"))
    tid = next(t for t, obs in load(TRACE).items()
               if "period" in (root_of(obs).get("input") or {}).get("question", ""))
    print(f"\n== 3. Open the trace (python3 tracing/view.py traces/demo.jsonl --trace {tid})")
    print(run("tracing/view.py", str(TRACE), "--trace", tid))
    print("   Reading it: retrieval found only leave sections (no policy covers period leave), and the model")
    print("   answered from the probation row instead of saying it doesn't know. So: a refusal case, not a search bug.")

    print("\n== 4. Make it an eval case (a DRAFT until HR signs it off)")
    cand = ROOT / "evals" / "candidates_demo.jsonl"
    cand.unlink(missing_ok=True)
    out = run("tracing/to_eval_case.py", str(TRACE), tid, "--user", "anu", "--expect", "refuse", "--out", str(cand),
              "--note", "complaint via HR: answered about probation when asked about period leave")
    case = json.loads(cand.read_text().splitlines()[0])
    print("   " + json.dumps({k: case[k] for k in ("id", "user", "q", "expect", "status")}, ensure_ascii=False))
    print("   " + "\n   ".join(l for l in out.splitlines() if not l.startswith((" ", "{", "}"))))
    print("   Word matching found no twin, but a person would spot HR34 ('menstrual leave') in golden_hr_v1:")
    print("   the same gap. Add this wording as a variant of HR34; both stay red until the M8.14 guardrail fix.")
    cand.unlink(missing_ok=True)

    print("\n== 5. The errors and the personal data")
    print(run("tracing/view.py", str(TRACE), "--errors"))
    masked = [root_of(o)["input"]["question"] for o in load(TRACE).values()
              if "call me" in root_of(o)["input"]["question"]]
    print(f"   The phone number never reached the trace file: {masked[0]!r}")

    print("\n== 6. Cost and latency for the day (python3 tracing/dashboard.py traces/demo.jsonl --route /ask)")
    print(run("tracing/dashboard.py", str(TRACE), "--route", "/ask"))


if __name__ == "__main__":
    main()
