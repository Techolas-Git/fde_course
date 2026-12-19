# Shell practice: a slow program to run in the background and stop.
# Run it:      python3 countdown.py
# Background:  python3 countdown.py &      then: jobs, ps, kill <PID>
import time

for seconds_left in range(300, 0, -1):
    print(f"{seconds_left} seconds left", flush=True)
    time.sleep(1)
print("Countdown finished")
