"""M4.06: the anatomy of a good prompt. Build one from its 6 parts and see what the model receives.

    python3 prompting/prompt_anatomy.py
"""
PARTS = {
    "role": "You are the booking assistant for Pepper Tree, a restaurant in Kochi (made up for this example).",
    "task": "Reply to the customer's message about a table booking.",
    "context": "<hours>Lunch 12:00–15:00, dinner 19:00–23:00</hours>\n<today>Monday 14 December 2026 (IST)</today>",
    "constraints": "- Confirm only what the customer said; ask for anything missing (date, time, people, name, phone).\n"
                   "- Reply in the customer's language and script.\n- If you are unsure, say so and offer a call back.",
    "examples": "<example>\nCustomer: table for 2 tonight?\nAssistant: Happy to help! What time would you like, and may I have your name and phone number?\n</example>",
    "output_format": "1–2 short sentences, plain text.",
}

WEAK = "You are a restaurant bot. Answer the customer. Don't be rude and don't make mistakes."


def build(parts):
    """Each part in its own XML-style tag, in a fixed order."""
    return "\n\n".join(f"<{name}>\n{text}\n</{name}>" for name, text in parts.items())


if __name__ == "__main__":
    strong = build(PARTS)
    print("WEAK PROMPT:", WEAK, "\n")
    print("STRONG PROMPT (6 parts):")
    print(strong)
    print(f"\nweak: {len(WEAK.split())} words · strong: {len(strong.split())} words · "
          f"parts present: {', '.join(PARTS)}")
