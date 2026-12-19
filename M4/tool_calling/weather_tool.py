"""Exercise T1: one weather tool, defined once, shown in all 3 providers' formats, then run in the loop.

    python3 tool_calling/weather_tool.py                       # prints the 3 formats + runs the offline loop
    python3 tool_calling/weather_tool.py --provider gemini     # same loop on a real model (key needed)

The weather data is made up (course data), so the output never changes.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm.scripted import RuleModel, call, last_results, last_user_text
from llm.tool_loop import run_tool_loop
from llm.tools import Tool

WEATHER = {"Kochi": (31, "humid, light rain in the evening", 70), "Thrissur": (32, "cloudy", 40),
           "Kozhikode": (30, "heavy rain", 90), "Munnar": (19, "misty", 30)}


class UnknownCity(Exception):
    pass


def get_weather(city: str) -> dict:
    if city not in WEATHER:
        raise UnknownCity(f"No data for {city!r}. Known cities: {', '.join(WEATHER)}")
    t, sky, rain = WEATHER[city]
    return {"city": city, "temp_c": t, "sky": sky, "chance_of_rain_pct": rain}


WEATHER_TOOL = Tool(
    name="get_weather",
    description="Today's weather for ONE Kerala city: temperature in °C, sky, and chance of rain in %. "
                "Use it when the user asks about weather, rain or what to wear today.",
    input_schema={"type": "object",
                  "properties": {"city": {"type": "string", "enum": list(WEATHER),
                                          "description": "City name, e.g. Kochi"}},
                  "required": ["city"], "additionalProperties": False},
    fn=get_weather)


def policy(transcript):
    res = last_results(transcript)
    if res:
        _, w, err = res[-1]
        if err:
            return "text", "Sorry, I couldn't get the weather right now."
        umbrella = "Take an umbrella." if w["chance_of_rain_pct"] >= 50 else "You probably won't need an umbrella."
        return "text", f"{w['city']} today: {w['temp_c']}°C, {w['sky']}, {w['chance_of_rain_pct']}% chance of rain. {umbrella}"
    for city in WEATHER:
        if city.lower() in last_user_text(transcript).lower():
            return "tools", [call("get_weather", city=city)]
    return "text", "Which city? I have Kochi, Thrissur, Kozhikode and Munnar."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", default="scripted")
    a = ap.parse_args()
    for name, fmt in (("CLAUDE", WEATHER_TOOL.for_claude()), ("OPENAI", WEATHER_TOOL.for_openai()),
                      ("GEMINI", {"function_declarations": [WEATHER_TOOL.for_gemini()]})):
        print(f"--- {name} ---\n{json.dumps(fmt, indent=1, ensure_ascii=False)[:400]}")
    model = RuleModel(policy) if a.provider == "scripted" else __import__(
        "llm.tool_providers", fromlist=["x"]).get_tool_model(a.provider)
    print()
    for q in ["Do I need an umbrella in Kozhikode today?", "Weather in Munnar?"]:
        r = run_tool_loop(model, q, [WEATHER_TOOL], max_steps=3, log=lambda s: print("  " + s))
        print(f"Q: {q}\nA: {r.answer}\n")


if __name__ == "__main__":
    main()
