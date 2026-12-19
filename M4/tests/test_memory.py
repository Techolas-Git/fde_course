import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from llm import Message, get_client
from support_assistant.core import Conversations, reply_events
from support_assistant.cost_log import CostLog
from support_assistant.memory import summarise_old_turns, trim_history

count_words = lambda s: len(s.split())


def chat(n):
    out = []
    for i in range(n):
        out += [Message("user", f"question {i} " * 5), Message("assistant", f"answer {i} " * 10)]
    return out


def test_short_history_is_untouched():
    h = chat(2)
    assert trim_history(h, max_tokens=1000, count=count_words) == h


def test_trim_keeps_newest_and_starts_with_user():
    h = chat(10) + [Message("user", "latest question")]
    kept = trim_history(h, max_tokens=60, count=count_words)
    assert kept[-1].content == "latest question"
    assert kept[0].role == "user"
    assert sum(count_words(m.content) for m in kept) <= 60


def test_newest_message_kept_even_if_too_long():
    h = [Message("user", "word " * 500)]
    assert trim_history(h, max_tokens=10, count=count_words) == h


def test_summary_replaces_old_turns():
    llm = get_client("fake", first_token_delay=0, per_token_delay=0)
    summary, recent = summarise_old_turns(chat(6), llm, keep_last=4)
    assert summary and len(recent) == 4 and recent[0].role == "user"


def test_assistant_remembers_name_only_with_memory():
    llm = get_client("fake", first_token_delay=0, per_token_delay=0)
    for memory, expect in [(True, "Anjali"), (False, "don't know")]:
        store, log = Conversations(), CostLog()
        cid = store.new()
        list(reply_events(cid, "My name is Anjali.", store, llm, log, memory=memory))
        text = "".join(e.get("text", "") for e in reply_events(cid, "What is my name?", store, llm, log, memory=memory))
        assert expect in text
        assert len(log.rows) == 2
