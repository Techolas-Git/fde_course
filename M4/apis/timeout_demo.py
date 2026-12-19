"""Never wait forever. Give every call a deadline and a clear message for the user.

Real SDKs take a timeout setting (our LLMClient passes `timeout=` to each one).
This demo shows the idea with a deliberately slow fake model.   python3 apis/timeout_demo.py
"""
import concurrent.futures as cf
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm import Message, TimedOut, get_client

USER_MESSAGE = "Sorry, our assistant is taking too long right now. Please try again in a minute."


def call_with_deadline(fn, seconds):
    pool = cf.ThreadPoolExecutor(max_workers=1)
    try:
        return pool.submit(fn).result(timeout=seconds)
    except cf.TimeoutError:
        raise TimedOut(f"no reply within {seconds} s")
    finally:
        pool.shutdown(wait=False, cancel_futures=True)


if __name__ == "__main__":
    slow = get_client("fake", first_token_delay=3.0)      # pretend the provider is struggling
    msgs = [Message("user", "Where is my order?")]
    try:
        call_with_deadline(lambda: slow.chat(msgs), seconds=1.0)
    except TimedOut as e:
        print(f"log for us   : TimedOut: {e}")
        print(f"shown to user: {USER_MESSAGE}")
