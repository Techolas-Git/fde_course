"""Tests for M7.10, M7.11 and M7.21 course code (python3 -m pytest -q tests)."""
import sys
import tempfile
from pathlib import Path

import pytest

M7 = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(M7))

from reliability.circuit_breaker import CircuitBreaker, CircuitOpen     # noqa: E402
from reliability.clock import FakeClock                                 # noqa: E402
from reliability.degrade import SearchCache                             # noqa: E402
from reliability.flaky import FlakySearch                               # noqa: E402
from reliability.limits import RunBudget, BudgetExceeded, DailyLedger   # noqa: E402
from reliability.reliable_agent import run                              # noqa: E402
from reliability.retry import retry, Transient, Permanent               # noqa: E402
from voice.booking import parse                                         # noqa: E402
from voice.pipeline import run_turn, first_audio_ms                     # noqa: E402
from voice.turns import end_of_speech, frames, play_with_barge_in       # noqa: E402
from voice.wer import wer, key_details                                  # noqa: E402
from voice.consent import ConsentFlow                                   # noqa: E402

Q = "Is rooftop solar worth it for a 3-bedroom home in Kochi?"


def cache():
    return SearchCache(Path(tempfile.mkdtemp()) / "c.json")


def test_wer_counts_malayalam_vowel_signs():
    assert wer("ബുക്കിംഗ് ക്യാൻസൽ ചെയ്യണം", "ബുക്കിംഗ് ക്യാൻസൽ ചെയ്യണോ") == pytest.approx(1 / 3)
    assert key_details("for four at eight") == [4, 8]


def test_streaming_speaks_sooner_than_waiting_for_everything():
    assert first_audio_ms(run_turn(streaming=True)) < first_audio_ms(run_turn(streaming=False))


def test_barge_in_stops_the_bot_and_a_cough_does_not():
    reply = ["One.", "Two two two.", "Three three."]
    assert play_with_barge_in(reply, frames("." * 5 + "SSS" + "." * 50))["action"] == "finished"
    r = play_with_barge_in(reply, frames("." * 5 + "S" * 20))
    assert r["dropped"] and r["stopped_at_ms"] is not None


def test_end_of_speech_waits_for_the_silence():
    assert end_of_speech(frames("SSSS" + "." * 20), 300) == 4 * 20 + 300


def test_no_recording_without_a_clear_yes():
    f = ConsentFlow()
    f.say()
    f.hear("no, not okay")
    assert f.recording is False
    g = ConsentFlow()
    g.say()
    g.hear("hmm")
    g.hear("what")
    assert g.recording is False


def test_booking_parse_english_and_manglish():
    assert parse("table for four on saturday at 8 pm") == {"day": "saturday", "time": "8 pm", "people": 4}
    assert parse("saturday oru table venam naalu peru ettu manikku")["time"] == "8 pm"


def test_budget_stops_before_passing_and_daily_ledger_refuses():
    b = RunBudget(max_steps=20, max_rs=0.01)
    with pytest.raises(BudgetExceeded):
        while True:
            b.check(next_rs=0.003)
            b.record(rs=0.003)
    assert b.rs <= 0.01
    led = DailyLedger(per_user_rs=0.02)
    led.allow("R04", "d1", 0.015)
    with pytest.raises(BudgetExceeded):
        led.allow("R04", "d1", 0.01)


def test_retry_only_transient():
    calls = []
    def perm():
        calls.append(1)
        raise Permanent("401")
    with pytest.raises(Permanent):
        retry(perm, attempts=3, clock=FakeClock())
    assert len(calls) == 1
    it = iter([Transient("503"), "ok"])
    def flaky():
        x = next(it)
        if isinstance(x, Exception):
            raise x
        return x
    assert retry(flaky, attempts=3, clock=FakeClock()) == "ok"


def test_circuit_breaker_opens_refuses_and_recovers():
    clock, calls = FakeClock(), []
    br = CircuitBreaker("s", fail_max=2, reset_after=30, clock=clock)
    def bad():
        calls.append(1)
        raise ConnectionError("down")
    for _ in range(2):
        with pytest.raises(ConnectionError):
            br.call(bad)
    with pytest.raises(CircuitOpen):
        br.call(bad)
    assert len(calls) == 2 and br.state == "open"
    clock.advance(31)
    assert br.call(lambda: "ok") == "ok" and br.state == "closed"


def test_agent_degrades_honestly_when_search_is_down():
    r = run(Q, FlakySearch("down"), cache=cache())
    assert r["stopped"] == "degraded" and "won't guess" in r["answer"]


def test_agent_uses_a_dated_saved_search_when_down():
    c = cache()
    run(Q, cache=c)
    r = run(Q, FlakySearch("down"), cache=c)
    assert r["stopped"] == "answered" and r["answer"].startswith("(Search is down")


def test_runaway_loop_never_passes_the_rupee_budget():
    from agentkit.model import CourseModel
    r = run(Q, model=CourseModel(faults={"loop"}), cache=cache(), loop_limit=None)
    assert r["stopped"] == "limit" and r["rs"] <= 0.05


def test_eval_suite_passes_and_catches_the_faulty_agent():
    from agent_evals.runner import run_suite
    assert all(r["ok"] for r in run_suite(verbose=False))
    bad = {r["id"]: r for r in run_suite(faulty=True, verbose=False)}
    assert not bad["R5"]["ok"] and not bad["R5"]["fails"]["outcome"] and bad["R5"]["fails"]["path"]
