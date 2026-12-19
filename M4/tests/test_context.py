from llm import Message
from support_assistant.context import build_context, minimal_customer


def history(n):
    out = []
    for i in range(n):
        out += [Message("user", f"q{i} " * 40), Message("assistant", f"a{i} " * 40)]
    return out


def test_fits_budget_and_keeps_newest():
    ctx = build_context("rules " * 50, {}, "", history(20), "latest question", budget=600)
    assert ctx.tokens <= 600
    assert ctx.messages[-1].content == "latest question"
    assert ctx.messages[0].role == "user"
    assert "q19" in ctx.messages[-3].content


def test_private_fields_never_enter_the_context():
    rec = {"first_name": "Anjali", "phone": "9847012345", "email": "a@b.in", "address": "x", "order_id": "NK-1042"}
    assert minimal_customer(rec) == {"first_name": "Anjali", "order_id": "NK-1042"}
    ctx = build_context("rules", rec, "", [], "hi")
    assert "9847012345" not in ctx.system and "a@b.in" not in ctx.system
