from sdk_doubles import AnthropicDouble, GeminiDouble, OpenAIDouble
from llm import Message
from llm.providers import ClaudeClient, GeminiClient, OpenAIClient, strict_schema
from structured import Booking, Triage

J = '{"intent": "other", "order_id": null, "language": "en", "needs_human": false}'
M = [Message("user", "hi")]


def test_claude_uses_output_config_with_strict_schema():
    d = AnthropicDouble(text=J)
    ClaudeClient(client=d).chat_json(M, Triage.model_json_schema(), system="s")
    fmt = d.sent["output_config"]["format"]
    assert fmt["type"] == "json_schema" and fmt["schema"]["additionalProperties"] is False


def test_openai_uses_text_format_strict():
    d = OpenAIDouble(text=J)
    OpenAIClient(client=d).chat_json(M, Triage.model_json_schema(), name="Triage")
    f = d.sent["text"]["format"]
    assert f["type"] == "json_schema" and f["strict"] is True and f["name"] == "Triage"


def test_gemini_uses_mime_type_and_json_schema():
    d = GeminiDouble(text=J)
    GeminiClient(client=d).chat_json(M, Triage.model_json_schema(), system="s")
    assert d.sent["config"]["response_mime_type"] == "application/json"
    assert "response_json_schema" in d.sent["config"]


def test_strict_schema_requires_everything_and_drops_defaults():
    s = strict_schema(Booking.model_json_schema())
    assert set(s["required"]) == set(s["properties"])
    assert "default" not in str(s)
