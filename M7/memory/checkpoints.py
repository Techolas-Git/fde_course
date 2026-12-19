"""M7.02 · Checkpoints: save after every step, resume after a crash, replay from an earlier step.

    python3 memory/checkpoints.py

The researcher graph runs with a PostgreSQL checkpointer (one thread per user/run). The 'read' node is made to
crash on its 3rd call (step 4). Running the thread again with input None RESUMES from the last saved step:
steps 1-3 are not repeated. Then we list the history and REPLAY from step 2 (useful when debugging).
Real LangGraph: same calls with PostgresSaver (langgraph-checkpoint-postgres); VERIFY on a lab PC.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from agentkit.lg import PgSaver, GraphCrash          # noqa: E402
from graphs import researcher_graph as R             # noqa: E402

calls = {"read": 0}
CRASH_ON_READ = 3


def flaky_read(state):
    calls["read"] += 1
    if calls["read"] == CRASH_ON_READ:
        raise GraphCrash("the search service dropped the connection while reading a page")
    return R.do_read(state)


def run(app, inp, cfg, label):
    print(label)
    try:
        for upd in app.stream(inp, cfg):
            node = next(iter(upd))
            print(f"  ran {node}" + (f" -> {upd[node]['pages'][0]['id']}" if node == "read" else ""))
    except GraphCrash as e:
        print(f"  CRASH: {e}")


if __name__ == "__main__":
    saver = PgSaver()
    cfg = {"configurable": {"thread_id": "anu-solar-1"}}
    saver.delete("anu-solar-1")
    app = R.build(checkpointer=saver, read_node=flaky_read)
    q = "Is rooftop solar worth it for a 3-bedroom home in Kochi?"
    run(app, {"question": q}, cfg, "RUN 1")
    snap = app.get_state(cfg)
    print(f"  saved: step {snap.step} ({snap.node}), next = {list(snap.next)}, pages so far = {[p['id'] for p in snap.values['pages']]}")
    run(app, None, cfg, "RUN 2: invoke(None, same thread) -> resume")
    print("HISTORY (newest first)")
    for h in app.get_state_history(cfg):
        print(f"  step {h.step}: {h.node:<6} pages={[p['id'] for p in h.values.get('pages', [])]}  next={list(h.next)}")
    print("REPLAY from step 2 (re-runs everything after it)")
    calls["read"] = 10                                    # no crash this time
    cfg2 = {"configurable": {"thread_id": "anu-solar-1", "checkpoint_id": 2}}
    run(app, None, cfg2, "  (same thread, checkpoint_id=2)")
    print("final answer starts:", app.get_state(cfg).values["answer"][:70], "...")
