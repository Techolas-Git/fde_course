"""7-minute demo timer for rehearsals and demo day: tells you which part you should be on.

Usage:  python tools/demo_timer.py            (real time, 7 minutes)
        python tools/demo_timer.py --plan     (just print the plan)
"""
import sys
import time

PLAN = [  # (seconds, part)
    (30, "1. The dealer's problem"),
    (90, "2. Live prediction for a real car"),
    (90, "3. Dashboard: ONE insight"),
    (90, "4. The memo's top recommendation"),
    (60, "5. What the model can't do yet"),
    (60, "6. What you'd do next"),
]


def mmss(s):
    return f"{int(s) // 60}:{int(s) % 60:02d}"


def main():
    start = 0
    print("Demo plan: 7 minutes, then 3 minutes of questions")
    for secs, part in PLAN:
        print(f"  {mmss(start)}–{mmss(start + secs)}  {part}")
        start += secs
    print(f"  total {mmss(start)}")
    if "--plan" in sys.argv:
        return
    input("\nPress Enter to start...")
    t0 = time.time()
    for secs, part in PLAN:
        end = time.time() + secs
        while (left := end - time.time()) > 0:
            print(f"\r{mmss(time.time() - t0)}  NOW: {part:<36} {mmss(left)} left in this part ", end="", flush=True)
            time.sleep(0.5)
        print(f"\r{mmss(time.time() - t0)}  done: {part:<60}")
    print("\nTIME. Stop and say: 'Happy to take questions.'")


if __name__ == "__main__":
    main()
