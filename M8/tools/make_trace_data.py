"""Make data/traces/hr_traces_sample.jsonl: seven days of COURSE-MADE traces for the HR assistant (M8.13).

Not real traffic. The numbers follow simple rules so the budget lessons have something realistic to find:
  model time = 300 ms + 0.35 ms per input token + 12 ms per output token, with some noise; 4% of calls hit a slow
  provider moment (x2.5); 5% of questions go to the bigger model (hr-smart, slower and dearer).
  On 14 Dec a release (prompt hr-answer v4) started sending 6 chunks instead of 3 and asked for longer answers.
Prices: course-small like claude-haiku-5-5 (US$0.10 / 0.50 per million tokens), course-large like claude-sonnet-5-5
(US$2 / 10), checked 15 Dec 2026, at Rs 93 per US$.

    python3 tools/make_trace_data.py          # same file every time (seeded)
"""
import hashlib
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "traces" / "hr_traces_sample.jsonl"
IST = timezone(timedelta(hours=5, minutes=30))
PRICE = {"course-small": (0.10, 0.50), "course-large": (2.0, 10.0)}
RATE = 93


def main(seed=42):
    rng = random.Random(seed)
    golden = json.loads((ROOT / "data" / "hr_eval" / "golden_hr_v1.json").read_text())["items"]
    questions = [g["q"] for g in golden if g["type"] in ("easy", "hard", "multi_step", "tricky")]
    weights = [1 / (i + 1) ** 0.9 for i in range(len(questions))]            # a few questions are asked a lot
    users = ["u_" + hashlib.sha256(f"user{i}".encode()).hexdigest()[:10] for i in range(80)]
    n_id = 0

    def oid(n=8):
        nonlocal n_id
        n_id += 1
        return hashlib.sha256(f"{seed}-{n_id}".encode()).hexdigest()[:n]

    lines = []
    for day in range(7):
        date = datetime(2026, 12, 10, tzinfo=IST) + timedelta(days=day)
        weekend = date.weekday() >= 5
        after_release = date.day >= 14
        n = rng.randint(40, 60) if weekend else rng.randint(170, 230)
        for _ in range(n):
            t = date + timedelta(hours=rng.uniform(9, 19))
            q = rng.choices(questions, weights)[0]
            if rng.random() < 0.75:                         # people word the same question differently
                q = rng.choice(["hi, ", "pls tell me ", "quick one: ", "", "hello, ", "can you tell me: "]) + \
                    q[0].lower() + q[1:] + rng.choice(["", " thanks", " pls", "??", " (asking for my team)", " :)"])
            model = "course-large" if rng.random() < 0.05 else "course-small"
            k = 6 if after_release else 3
            tin = max(150, int(rng.gauss(260 * k / 3 * (1.6 if after_release else 1.0) + 120, 70)))
            tout = max(8, int(rng.gauss(85 if after_release else 55, 18)))
            ms_model = 300 + 0.35 * tin + 12 * tout
            ms_model *= rng.lognormvariate(0, 0.18)
            if model == "course-large":
                ms_model *= 2.2
            if rng.random() < 0.04:
                ms_model *= 2.5                                             # a slow provider moment
            ms_search = rng.lognormvariate(3.2, 0.35) * (1.3 if after_release else 1.0)   # ~25 ms; more chunks
            ms_check = rng.uniform(0.3, 1.2)
            error = rng.random() < 0.004
            total = ms_search + (0 if error else ms_model) + ms_check + rng.uniform(5, 25)
            pin, pout = PRICE[model]
            rs = 0.0 if error else round((tin * pin + tout * pout) / 1e6 * RATE, 5)
            tid, user = oid(12), rng.choice(users)
            root_id = oid()
            prompt = "hr-answer v4" if after_release else "hr-answer v3"
            base = {"trace_id": tid, "user_id": user, "session_id": None, "tags": ["hr-assistant", "prod"]}
            obs = [
                {**base, "id": oid(), "parent_id": root_id, "type": "span", "name": "search", "ms": round(ms_search, 1),
                 "start": t.isoformat(timespec="milliseconds"), "input": {"k": k}, "output": {"hits": k},
                 "model": None, "usage": {}, "cost": {}, "level": "DEFAULT", "status_message": None, "metadata": {}},
                {**base, "id": oid(), "parent_id": root_id, "type": "generation", "name": "model",
                 "ms": round(0 if error else ms_model, 1), "start": t.isoformat(timespec="milliseconds"),
                 "input": None, "output": None, "model": model,
                 "usage": {} if error else {"input": tin, "output": tout},
                 "cost": {} if error else {"total_rs": rs}, "level": "ERROR" if error else "DEFAULT",
                 "status_message": "model service returned 529" if error else None, "metadata": {}},
            ]
            if not error:
                obs.append({**base, "id": oid(), "parent_id": root_id, "type": "span", "name": "check citations",
                            "ms": round(ms_check, 1), "start": t.isoformat(timespec="milliseconds"), "input": None,
                            "output": None, "model": None, "usage": {}, "cost": {}, "level": "DEFAULT",
                            "status_message": None, "metadata": {}})
            obs.append({**base, "id": root_id, "parent_id": None, "type": "span", "name": "ask", "ms": round(total, 1),
                        "start": t.isoformat(timespec="milliseconds"), "input": {"question": q},
                        "output": None if error else {"refused": False}, "model": None, "usage": {},
                        "cost": {"total_rs": rs}, "level": "ERROR" if error else "DEFAULT",
                        "status_message": "503 to the user" if error else None,
                        "metadata": {"route": "/ask", "prompt": prompt}})
            lines.append((t, obs))
    lines.sort(key=lambda x: x[0])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w") as f:
        for _, obs in lines:
            for o in obs:
                f.write(json.dumps(o, ensure_ascii=False) + "\n")
    print(f"wrote {len(lines)} course-made requests to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
