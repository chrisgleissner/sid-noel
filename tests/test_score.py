"""Score checks: every region builds, the cycle has the declared length, notes sit on the grid and inside
the SID frequency range, and harmony clashes stay below budget. Each check is also shown to fail on a
score with an injected defect."""

import subprocess
import sys

import pytest
import score_checks as sc

# Beats per region as built on 2026-11-29. A change here is deliberate (a region was lengthened or
# shortened) and must be accompanied by a recheck of the cycle length and the chapter list.
REGION_BEATS = {
    "r01_embers": 160, "r02_hearth": 342, "r03_noel": 342, "r04_window": 332, "r05_bells": 332,
    "r06_wassail": 340, "r07_holynight": 336, "r08_gloria": 346, "r09_faithful": 334, "r10_return": 200,
}


def test_every_region_builds_with_its_declared_length(cycle):
    regions, _, _ = cycle
    assert {r.module: r.beats for r in regions} == REGION_BEATS


def test_cycle_length_is_44_to_46_minutes(cycle):
    regions, doc, _ = cycle
    total = sum(r.beats for r in regions)
    assert total == 3064
    assert sc.check_length(total) == []
    assert 44 < sc.beats_to_minutes(total) < 46


def test_cycle_length_check_fails_outside_the_window():
    assert "min" in sc.check_length(2000)[0]
    assert sc.check_length(4000)


def test_score_passes_grid_and_range_checks(cycle):
    _, doc, _ = cycle
    assert sc.check_score(doc, whole_cycle=True) == []


def test_clashes_stay_below_budget_per_region(cycle):
    regions, doc, _ = cycle
    counts = sc.clash_counts(doc, [(r.start, r.end) for r in regions])
    over = {r.module: n for r, n in zip(regions, counts) if n > sc.MAX_CLASHES_PER_REGION}
    assert not over


def mini_doc(*grooves, length=1.0):
    """A score with one voice per groove string; each voice plays its groove for one 4-beat bar."""
    return {"meter": 4,
            "voices": [{"id": i, "name": f"v{i}", "patterns": {"p": {"length": length, "groove": g}}}
                       for i, g in enumerate(grooves, 1)],
            "timeline": [{"section": "s", "bars": 1, "layers": {f"v{i}": "p" for i in range(1, len(grooves) + 1)}}]}


def test_clash_counts_detect_an_injected_minor_second():
    assert sc.clash_counts(mini_doc("C4 ~ ~ ~", "Db4 ~ ~ ~"), [(0, 4)]) == [1]
    assert sc.clash_counts(mini_doc("C4 ~ ~ ~", "D4 ~ ~ ~"), [(0, 4)]) == [0]  # a major second is accepted


def _note(start, end, midi, voice=1):
    return [start, end, midi, voice, "s"]


def test_grid_check_flags_an_off_grid_duration():
    assert sc.check_grid([_note(0, 1.0, 60), _note(1.0, 1.75, 62)]) == []
    problems = sc.check_grid([_note(0, 1.0, 60), _note(1.0, 1.7, 62)])
    assert problems and "off the 0.25-beat grid" in problems[0]


def test_range_check_flags_notes_the_sid_cannot_play():
    assert sc.check_range([_note(0, 1, 60)]) == []
    assert sc.midi_to_frequency_word(sc.MAX_MIDI) <= 0xFFFF
    assert sc.midi_to_frequency_word(sc.MAX_MIDI) <= 0xFFFF < sc.midi_to_frequency_word(sc.MAX_MIDI + 1)
    assert "outside MIDI" in sc.check_range([_note(0, 1, 120)])[0]
    assert "outside MIDI" in sc.check_range([_note(0, 1, 3)])[0]


def test_check_score_reports_an_empty_score():
    assert "no note events" in sc.check_score({"meter": 4, "voices": [], "timeline": []})[0]


def test_a_score_with_an_off_grid_note_is_rejected():
    assert sc.check_score(mini_doc("C4 D4 E4 F4")) == []
    assert any("grid" in p for p in sc.check_score(mini_doc("C4 D4 E4 F4", length=0.3)))
    assert any("outside MIDI" in p for p in sc.check_score(mini_doc("C9 ~ ~ ~")))


@pytest.mark.slow
def test_cycle_build_is_deterministic(cycle, tmp_path):
    """A fresh process produces the same master.yaml byte for byte (fixed seed, no clock input)."""
    _, _, master = cycle
    subprocess.run([sys.executable, str(sc.ROOT / "music" / "cycle.py")], check=True, cwd=sc.ROOT,
                   env={"SIDNOEL_BUILD_DIR": str(tmp_path), "PATH": ""}, stdout=subprocess.DEVNULL)
    assert (tmp_path / "master.yaml").read_bytes() == master.read_bytes()
