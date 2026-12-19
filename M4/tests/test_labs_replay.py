"""The course scripts run end to end on the recorded SAMPLE replies (no key, no internet)."""
from structured_demos.booking_lab import load as load_bookings, run as run_bookings
from structured_demos.intent_demo import load as load_intents, run as run_intents
from evals.run_prompt_eval import load, score
from llm import get_client


def test_prompt_versions_improve_on_the_sample_run():
    llm, items = get_client("replay"), load()
    assert [score(llm, v, items)[0] for v in ("v1", "v2", "v3")] == [12, 17, 19]


def test_booking_lab_scores(capsys):
    assert run_bookings(get_client("replay"), load_bookings(), verbose=False)[:2] == (74, 14)
    assert run_bookings(get_client("replay", model="local"), load_bookings(), verbose=False)[:2] == (69, 9)


def test_intent_accuracy(capsys):
    assert run_intents(get_client("replay"), load_intents(), verbose=False) == 0.95
