"""LLM_MODEL belongs to LLM_PROVIDER: other providers named by a script get their own default model."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from llm import DEFAULT_MODELS, get_client


def test_env_model_used_with_env_provider(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "fake")
    monkeypatch.setenv("LLM_MODEL", "claude-haiku-5-5")      # the course trick: price the fake model as Haiku
    assert get_client().model == "claude-haiku-5-5"
    assert get_client("fake").model == "claude-haiku-5-5"


def test_env_model_not_sent_to_other_providers(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "claude")
    monkeypatch.setenv("LLM_MODEL", "claude-haiku-5-5")
    assert get_client("fake").model == DEFAULT_MODELS["fake"]


def test_env_model_goes_to_the_scripts_provider_when_no_env_provider(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    monkeypatch.setenv("LLM_MODEL", "local")                 # LLM_MODEL=local python3 structured_demos/booking_lab.py
    assert get_client("replay").model == "local"
