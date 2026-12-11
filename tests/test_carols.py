"""Golden interval and rhythm sequences for the carols. The constants in the region modules are the
source of truth for the melodies; an edit that changes a pitch or a duration fails here, so a change to
a carol is always deliberate. After an intended edit run:  python tests/test_carols.py --update"""

import json
from pathlib import Path

import pytest
import score_checks as sc

GOLDEN = Path(__file__).parent / "fixtures" / "carols.json"
CAROLS = json.loads(GOLDEN.read_text())


def source_text(spec):
    import importlib

    module, name = spec.split(".")
    return getattr(importlib.import_module(module), name)


@pytest.mark.parametrize("carol", sorted(CAROLS))
def test_carol_keeps_its_intervals_and_rhythm(carol):
    golden = CAROLS[carol]
    intervals, durations = sc.melody_signature(source_text(golden["source"]))
    assert intervals == golden["intervals"], f"{carol}: pitch sequence changed"
    assert durations == golden["durations"], f"{carol}: rhythm changed"


def test_five_named_carols_are_covered():
    assert {"jingle_bells", "silent_night", "o_holy_night_verse", "the_first_noel", "deck_the_halls"} <= set(CAROLS)


def test_known_melodic_facts():
    """Independent of the golden file: the openings that every listener knows."""
    jb = CAROLS["jingle_bells"]["intervals"]
    assert jb[:5] == [0, 0, 0, 0, 0] and jb[6] == 3  # "jin-gle bells" repeated, then the leap up a minor third
    verse = CAROLS["jingle_bells_verse"]["intervals"]
    assert verse[:4] == [9, -2, -2, -5]  # "Dash-ing through the snow": up a sixth, then down the scale
    sn = CAROLS["silent_night"]["intervals"]
    assert sn[:4] == [2, -2, -3, 3]  # "Si-lent night, ho-ly"
    assert CAROLS["the_first_noel"]["intervals"][:2] == [-2, -2]


def test_a_changed_note_is_detected():
    golden = CAROLS["silent_night"]
    text = source_text(golden["source"]).replace("Bb4:0.5", "B4:0.5", 1)
    intervals, _ = sc.melody_signature(text)
    assert intervals != golden["intervals"]


def test_a_changed_duration_is_detected():
    golden = CAROLS["silent_night"]
    text = source_text(golden["source"]).replace("Ab4:1.5", "Ab4:1", 1)
    assert sc.melody_signature(text)[1] != golden["durations"]


def test_signature_handles_rests_ties_and_markers():
    intervals, durations = sc.melody_signature("C4:1 r:1 E4:1 ~:2 ( G4:1 ) D5!:1")
    assert intervals == [4, 3, 7]
    assert durations == ["1", "3", "1", "1"]


if __name__ == "__main__":
    import sys

    if "--update" in sys.argv:
        out = {}
        for key, golden in CAROLS.items():
            i, d = sc.melody_signature(source_text(golden["source"]))
            out[key] = {"source": golden["source"], "intervals": i, "durations": d}
        text = "{\n" + ",\n".join(
            f' {json.dumps(k)}: {{"source": {json.dumps(v["source"])}, "intervals": {json.dumps(v["intervals"])},\n'
            f'  "durations": {json.dumps(v["durations"])}}}' for k, v in out.items()) + "\n}\n"
        GOLDEN.write_text(text)
