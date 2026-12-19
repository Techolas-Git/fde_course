"""M7.02 · The ready-made agent vs your own graph, on the same 5 tasks.

    python3 graphs/react_vs_custom.py

Ready-made (create_agent): the MODEL decides every step -> flexible, more model calls, harder to predict.
Custom graph: the steps are fixed in code (search, read the useful pages, write) -> fewer model calls,
easy to test, but it only does what you drew.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.model import CourseModel, rupees, est_tokens          # noqa: E402
from agentkit.prebuilt import create_agent, final_answer, tool_calls  # noqa: E402
from agentkit.tools import RESEARCH_TOOLS                            # noqa: E402
from graphs.researcher_graph import build                            # noqa: E402

TASKS = ["Is rooftop solar worth it for a 3-bedroom home in Kochi?",
         "How much does an electric scooter save on a daily commute?",
         "Should a home bakery in Kochi sell online or open a shop?",
         "Do I need a battery with rooftop solar?",
         "Where is the best biryani in Thalassery?"]


def main():
    print(f"{'task':<44} {'ready-made':>22} {'custom graph':>22}")
    print(f"{'':<44} {'model calls  tools':>22} {'model calls  steps':>22}")
    totals = [0, 0, 0.0, 0.0]
    for q in TASKS:
        m = CourseModel()
        st = create_agent(m, RESEARCH_TOOLS).invoke({"messages": [{"role": "user", "content": q}], "done": False})
        r_calls, r_tools = len(tool_calls(st)) + 1, len(tool_calls(st))
        r_cost = rupees(m.tokens_in, m.tokens_out)
        steps = 0
        for upd in build().stream({"question": q}):
            steps += 1
            if "write" in upd:
                ans = upd["write"]["answer"]
        c_cost = rupees(est_tokens(ans) * 3, est_tokens(ans))        # one model call: write from the pages read
        print(f"{q[:43]:<44} {r_calls:>11} {r_tools:>6}      {1:>11} {steps:>6}")
        totals = [totals[0] + r_calls, totals[1] + 1, totals[2] + r_cost, totals[3] + c_cost]
        same = final_answer(st).split("\nSources")[0][:60] == ans.split("\nSources")[0][:60]
        if not same:
            print(f"{'':<4}(answers differ)")
    print(f"\nModel calls in total: ready-made {totals[0]}, custom {totals[1]}")
    print(f"Rupees (small model, stand-in token counts): ready-made Rs {totals[2]:.3f}, custom Rs {totals[3]:.3f}")
    print("Both answered from the same pages. The ready-made agent could also search again or skip reading;")
    print("the custom graph cannot, which is exactly why it is cheaper and easier to test.")


if __name__ == "__main__":
    main()
