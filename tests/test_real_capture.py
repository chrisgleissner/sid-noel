"""Opt-in: run every check on a real capture directory.

    SIDNOEL_CAPTURE=capture/out/upic/u4b SIDNOEL_REFERENCE=build/ref4-preview.wav pytest -m capture
"""

import os
from pathlib import Path

import check_capture as cc
import pytest

pytestmark = pytest.mark.capture


def test_real_capture_passes_all_checks():
    directory = os.environ.get("SIDNOEL_CAPTURE")
    if not directory or not Path(directory).is_dir():
        pytest.skip("set SIDNOEL_CAPTURE to a capture directory")
    reference = os.environ.get("SIDNOEL_REFERENCE")
    results = cc.run_checks(directory, reference=reference or None, scene=os.environ.get("SIDNOEL_SCENE"))
    failed = {r.name: r.problems for r in results if r.problems}
    assert not failed
    assert any(not r.skipped for r in results)
