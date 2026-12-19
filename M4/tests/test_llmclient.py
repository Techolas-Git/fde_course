import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
sys.path.insert(0, os.path.dirname(__file__))

import pytest
from llm import Message, StreamResult, get_client, RateLimited
from llm.providers import ClaudeClient, GeminiClient, OpenAIClient
from sdk_doubles import AnthropicDouble, GeminiDouble, OpenAIDouble, RateLimitError

CHAT = [Message("user", "Hi"), Message("assistant", "Hello!"), Message("user", "Say hello in Malayalam")]


def test_claude_puts_system_separately_and_reads_usage():
    sdk = AnthropicDouble()
    r = ClaudeClient(client=sdk).chat(CHAT, system="Be brief.")
    assert sdk.sent["system"] == "Be brief."
    assert sdk.sent["messages"][1] == {"role": "assistant", "content": "Hello!"}
    assert (r.text, r.input_tokens, r.output_tokens) == ("Namaskaram!", 21, 5)


def test_openai_uses_instructions_and_output_text():
    sdk = OpenAIDouble()
    r = OpenAIClient(client=sdk).chat(CHAT, system="Be brief.")
    assert sdk.sent["instructions"] == "Be brief."
    assert sdk.sent["max_output_tokens"] == 500
    assert (r.text, r.input_tokens, r.output_tokens) == ("Namaskaram!", 19, 4)


def test_gemini_renames_assistant_to_model_and_uses_parts():
    sdk = GeminiDouble()
    r = GeminiClient(client=sdk).chat(CHAT, system="Be brief.")
    assert sdk.sent["contents"][1] == {"role": "model", "parts": [{"text": "Hello!"}]}
    assert sdk.sent["config"]["system_instruction"] == "Be brief."
    assert (r.input_tokens, r.output_tokens) == (17, 4)


@pytest.mark.parametrize("cls,sdk", [(ClaudeClient, AnthropicDouble), (OpenAIClient, OpenAIDouble),
                                     (GeminiClient, GeminiDouble)])
def test_every_provider_streams_the_same_way(cls, sdk):
    res = StreamResult()
    pieces = list(cls(client=sdk()).stream(CHAT, result=res))
    assert "".join(pieces) == "Namaskaram!"
    assert res.output_tokens in (4, 5) and res.first_token_seconds is not None


def test_sdk_429_becomes_our_rate_limited():
    with pytest.raises(RateLimited):
        ClaudeClient(client=AnthropicDouble(fail=RateLimitError())).chat(CHAT)


def test_switch_provider_with_one_setting(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "fake")
    assert get_client().provider == "fake"
    with pytest.raises(ValueError):
        get_client("mistral")
