import os

import pytest

from prompts.loader import PromptError, load_prompt, versions


def test_latest_is_highest_version():
    assert versions("support_system") == ["v1", "v2", "v3"]
    assert load_prompt("support_system").version == "v3"


def test_render_refuses_missing_and_unknown_placeholders():
    p = load_prompt("support_system", "v3")
    with pytest.raises(PromptError):
        p.render(store_name="Nila Kart")                       # facts missing
    with pytest.raises(PromptError):
        p.render(store_name="Nila Kart", facts="x", extra=1)   # unknown name


def test_render_fills_every_placeholder():
    text = load_prompt("booking_extract").render(business="B", today="2026-12-14", weekday="Monday", message="hi")
    assert "{{" not in text and "2026-12-14" in text


def test_every_version_is_in_the_changelog():
    for name in ("support_system", "booking_extract", "intent_classify"):
        log = open(os.path.join("prompts", name, "CHANGELOG.md"), encoding="utf-8").read()
        for v in versions(name):
            assert f"| {v} |" in log, f"{name} {v} missing from CHANGELOG"
