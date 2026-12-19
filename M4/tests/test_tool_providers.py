"""The 3 providers' tool-calling translation, tested with SDK-shaped doubles (no key, no internet).

Each double records what our code SENT and returns an object shaped like that SDK's reply,
so we test both directions: our transcript -> provider format, provider reply -> ToolCall.
"""
import json
import os
import sys
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tool_calling.weather_tool import WEATHER_TOOL
from llm.tool_loop import run_tool_loop
from llm.tool_providers import ClaudeTools, GeminiTools, OpenAITools


class Recorder:
    def __init__(self, replies):
        self.replies, self.sent = list(replies), []

    def __call__(self, **kw):
        self.sent.append(kw)
        return self.replies.pop(0)


def claude_double():
    rec = Recorder([
        NS(content=[NS(type="tool_use", id="toolu_1", name="get_weather", input={"city": "Kochi"})],
           usage=NS(input_tokens=300, output_tokens=20), stop_reason="tool_use"),
        NS(content=[NS(type="text", text="Kochi: 31°C, light rain.")], usage=NS(input_tokens=360, output_tokens=12),
           stop_reason="end_turn")])
    return NS(messages=NS(create=rec)), rec


def openai_double():
    rec = Recorder([
        NS(output=[NS(type="function_call", call_id="call_1", name="get_weather", arguments='{"city": "Kochi"}')],
           output_text="", usage=NS(input_tokens=300, output_tokens=20)),
        NS(output=[NS(type="message")], output_text="Kochi: 31°C, light rain.", usage=NS(input_tokens=360, output_tokens=12))])
    return NS(responses=NS(create=rec)), rec


def gemini_double():
    rec = Recorder([
        NS(function_calls=[NS(id=None, name="get_weather", args={"city": "Kochi"})], text=None,
           usage_metadata=NS(prompt_token_count=300, candidates_token_count=20)),
        NS(function_calls=None, text="Kochi: 31°C, light rain.",
           usage_metadata=NS(prompt_token_count=360, candidates_token_count=12))])
    return NS(models=NS(generate_content=rec)), rec


def run(model):
    return run_tool_loop(model, "Weather in Kochi?", [WEATHER_TOOL], log=lambda s: None)


def test_claude_round_trip():
    client, rec = claude_double()
    r = run(ClaudeTools(client=client))
    assert r.answer.startswith("Kochi") and r.steps == 2
    assert rec.sent[0]["tools"][0]["input_schema"]["required"] == ["city"]
    back = rec.sent[1]["messages"]
    assert back[1]["content"][0]["type"] == "tool_use"                        # we echo the model's request
    assert back[2]["content"][0] == {"type": "tool_result", "tool_use_id": "toolu_1", "is_error": False,
                                     "content": json.dumps({"city": "Kochi", "temp_c": 31, "sky": "humid, light rain in the evening", "chance_of_rain_pct": 70})}


def test_openai_round_trip():
    client, rec = openai_double()
    r = run(OpenAITools(client=client))
    assert r.answer.startswith("Kochi")
    assert rec.sent[0]["tools"][0]["type"] == "function"
    items = rec.sent[1]["input"]
    assert items[1]["type"] == "function_call" and items[2]["type"] == "function_call_output"
    assert items[2]["call_id"] == "call_1"


def test_gemini_round_trip():
    client, rec = gemini_double()
    r = run(GeminiTools(client=client))
    assert r.answer.startswith("Kochi")
    assert "function_declarations" in rec.sent[0]["config"]["tools"][0]
    parts = rec.sent[1]["contents"][2]["parts"]
    assert parts[0]["function_response"]["name"] == "get_weather"


def test_image_part_in_each_format():
    img = {"type": "image", "media_type": "image/jpeg", "data": "QUJD"}
    assert ClaudeTools._parts([img])[0]["source"]["type"] == "base64"
    assert OpenAITools._parts([img])[0]["image_url"].startswith("data:image/jpeg;base64,")
    assert GeminiTools._parts([img])[0]["inline_data"]["mime_type"] == "image/jpeg"
