"""Chat memory. The API remembers NOTHING between calls: the app must resend the
conversation every time. These helpers stop that history from growing forever.
"""
from llm import Message
from llm.fake import rough_tokens


def trim_history(messages, max_tokens=1500, count=rough_tokens):
    """Keep the most recent messages that fit in `max_tokens`.

    - The newest message is always kept.
    - We drop from the oldest end, and the kept part always starts with a user
      message (some providers reject a chat that starts with the assistant).
    """
    kept, used = [], 0
    for m in reversed(messages):
        t = count(m.content)
        if kept and used + t > max_tokens:
            break
        kept.append(m)
        used += t
    kept.reverse()
    while kept and kept[0].role != "user":
        kept.pop(0)
    return kept


def summarise_old_turns(messages, llm, keep_last=6):
    """Replace everything except the last `keep_last` messages with a short summary.

    Returns (summary_text, recent_messages). Put the summary into the system prompt:
    "Earlier in this chat: ...". One extra (cheap) call saves resending long history.
    """
    if len(messages) <= keep_last:
        return "", messages
    old, recent = messages[:-keep_last], messages[-keep_last:]
    while recent and recent[0].role != "user":
        old, recent = old + recent[:1], recent[1:]
    transcript = "\n".join(f"{m.role}: {m.content}" for m in old)
    r = llm.chat([Message("user", "Summarise this support chat in 2 lines. Keep names, order numbers "
                                  "and what the customer wants:\n\n" + transcript)],
                 system="You write short, factual summaries.", temperature=0, max_tokens=120)
    return r.text, recent
