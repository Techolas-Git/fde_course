"""Exercises T2 and T3: a tool error the model recovers from, and a step limit that stops a runaway loop.

    python3 tool_calling/tool_errors_and_limits.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tool_calling.weather_tool import WEATHER_TOOL, get_weather
from llm.pricing import cost_inr, rupees
from llm.scripted import RuleModel, call, last_results
from llm.tool_loop import run_tool_loop
from llm.tools import Tool

# ── T2: the model sends "Cochin"; the tool's error lists the known cities; the model tries again ──
LOOSE = Tool(WEATHER_TOOL.name, WEATHER_TOOL.description,
             {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]},  # no enum on purpose
             get_weather)


def recovering(transcript):
    res = last_results(transcript)
    if not res:
        return "tools", [call("get_weather", city="Cochin")]          # old name for Kochi
    _, out, err = res[-1]
    if err and "Kochi" in out["detail"]:
        return "tools", [call("get_weather", city="Kochi")]           # read the error, fixed the input
    return "text", f"Kochi today: {out['temp_c']}°C, {out['sky']}."


# ── T3: a payment service that is down; a model that keeps retrying the tool forever ──
def check_payment(order_id: str) -> dict:
    raise ConnectionError("payment service unreachable")


PAYMENT = Tool("check_payment", "Check whether an order is paid.",
               {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]},
               check_payment)


def stubborn(transcript):
    return "tools", [call("check_payment", order_id="NK-10234")]        # never gives up


def main():
    print("T2: error goes back to the model, model fixes its input")
    r = run_tool_loop(RuleModel(recovering), "Weather in Cochin?", [LOOSE], log=lambda s: print("  " + s))
    print(f"  answer: {r.answer}\n")

    print("T3: step limit")
    r = run_tool_loop(RuleModel(stubborn), "Is NK-10234 paid?", [PAYMENT], max_steps=4, log=lambda s: print("  " + s))
    print(f"  answer: {r.answer}")
    per_call = r.input_tokens / r.steps
    print(f"  {r.steps} model calls, {r.input_tokens} input tokens (each call re-sends the growing transcript)")
    for steps in (4, 50):
        est = sum(per_call * (1 + 0.5 * k) for k in range(steps))      # rough: transcript grows each step
        print(f"  without a limit, {steps} steps on claude-sonnet-5-5 ≈ {rupees(cost_inr('claude-sonnet-5-5', est, 20 * steps))} "
              f"for ONE question")


if __name__ == "__main__":
    main()
