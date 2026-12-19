"""M7.08 · The research brief waits for a person: interrupt -> approve / edit / reject -> resume.

    python3 approval/interrupt_resume.py            # all three answers, one thread each

How it works (real LangGraph works the same way):
  1. the `approve` node calls interrupt({...}); the run STOPS and its state is saved by the checkpointer
  2. a person sees the payload (a Slack message or a web page) and answers, maybe hours later
  3. invoke(Command(resume=answer), same thread_id) re-runs `approve`; this time interrupt() returns the answer
  4. `publish` acts on it: approve -> published; edit -> the person's text is published; reject -> nothing
A checkpointer is REQUIRED: without saved state there is nothing to resume.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.lg import MemorySaver, Command                 # noqa: E402
from research_team.langgraph_team import build               # noqa: E402

Q = "Should a Kochi family buy an electric scooter?"


def demo(answer, saver):
    app = build(checkpointer=saver, approval=True)
    cfg = {"configurable": {"thread_id": f"brief-{answer['choice']}"}}
    state = app.invoke({"question": Q}, cfg)
    pause = state["__interrupt__"][0]
    snap = app.get_state(cfg)
    print(f"PAUSED at '{pause.node}' (saved as step {snap.step}, next: {list(snap.next)}). Shown to the person:")
    print(f"  action: {pause.value['action']} · critic: {pause.value['critic']} · options: {pause.value['options']}")
    print(f"  brief starts: {pause.value['brief'].splitlines()[4][:80]}...")
    print(f"  published yet? {state.get('published', False)}")
    print(f"PERSON ANSWERS: {answer['choice']}" + (f" (with their own text, {len(answer['text'])} chars)" if answer.get("text") else ""))
    final = app.invoke(Command(resume=answer), cfg)
    print(f"RESUMED -> published: {final['published']}" +
          (f" · published text starts: {final['brief'][:50]}..." if answer["choice"] == "edit" else ""))
    print()


if __name__ == "__main__":
    saver = MemorySaver()
    demo({"choice": "approve"}, saver)
    demo({"choice": "edit", "text": "EDITED BY ANU: An electric scooter costs about Rs 0.25 per km to charge at home [1]."}, saver)
    demo({"choice": "reject", "reason": "Needs a source on battery life"}, saver)
    print("No answer at all? The run just stays paused. Nothing is published unless a person says yes.")
