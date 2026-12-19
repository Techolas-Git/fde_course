"""M4.12 demo step: a customer sends a photo of a damaged product; the assistant reads it,
checks the order and starts a return, but ONLY after the customer replies YES.

    python3 support_assistant/demo_photo_return.py                    # offline stand-in "vision"
    python3 support_assistant/demo_photo_return.py --provider claude  # real vision model

The confirmation is enforced by OUR code (confirm=...), not by the prompt: even if a
model calls start_return too early, run_tool() refuses until the customer said YES.
"""
import argparse
import base64
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm.tool_loop import run_tool_loop
from support_assistant.order_tools import DSN, GET_ORDER, START_RETURN
from support_assistant.policy import STORE_POLICY_TOOLS
from support_assistant.scripted_brain import YES, scripted_support_model

HERE = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(os.path.dirname(HERE), "multimodal", "photos")


def photo(name):
    data = base64.b64encode(open(os.path.join(PHOTOS, name), "rb").read()).decode()
    return {"type": "image", "media_type": "image/jpeg", "data": data}


def chat(model, history, content, confirm=None):
    shown = content if isinstance(content, str) else "[photo] " + " ".join(p.get("text", "") for p in content if p["type"] == "text")
    print(f"\nCUSTOMER: {shown}")
    r = run_tool_loop(model, content, [GET_ORDER, START_RETURN], system=STORE_POLICY_TOOLS, max_steps=4,
                      history=history, confirm=confirm, log=lambda s: print("  " + s))
    print(f"ASSISTANT: {r.answer}")
    return r.transcript


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="scripted")
    a = ap.parse_args()
    if a.provider == "scripted":
        model = scripted_support_model()
    else:
        from llm.tool_providers import get_tool_model
        model = get_tool_model(a.provider)

    print("=== A: clear photo, order inside the 7-day window ===")
    h = chat(model, [], [photo("damaged_tumbler.jpg"), {"type": "text", "text": "My tumbler came dented. Order NK-10240."}])
    said_yes = lambda call: True                       # the customer typed YES in the chat box
    h = chat(model, h, "YES", confirm=said_yes)

    print("\n=== B: the same photo again (safe to run twice) ===")
    chat(model, h, "YES", confirm=said_yes)

    print("\n=== C: blurry photo ===")
    chat(model, [], [photo("blurry_tumbler.jpg"), {"type": "text", "text": "Damaged item, NK-10250"}])

    print("\n=== D: the photo doesn't match the order ===")
    chat(model, [], [photo("damaged_tumbler.jpg"), {"type": "text", "text": "This came broken. NK-10250"}])


if __name__ == "__main__":
    main()
