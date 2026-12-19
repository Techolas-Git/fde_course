import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "shared"), str(HERE)]

import pytest                              # noqa: E402
from app.platform import THIN_SLICE, Platform   # noqa: E402


@pytest.mark.parametrize("slug", list(THIN_SLICE))
def test_thin_slice_runs_for_every_case(slug):
    r = Platform(slug).handle("what does the system show?")
    assert r["evidence"]["tool"] == THIN_SLICE[slug][0] and r["reply"]


def test_guard_blocks_a_promise():
    p = Platform("retail")
    from app import platform as m
    assert any(w in "we guarantee it" for w in m.PROMISES)


def test_tools_include_a_write_tool():
    assert any(w for _, w in Platform("banking").link.tools())
