"""Score checks: every region builds, the cycle has the declared length, notes sit on the grid and inside
the SID frequency range, and harmony clashes stay below budget. Each check is also shown to fail on a
score with an injected defect."""

import subprocess
import sys

import pytest
import score_checks as sc

# Length window per region in seconds. Regions have their own tempos (frames per beat per block), so the
# window is in time, not beats: the inner regions last 4.5-5.5 minutes, the opening and closing regions 2-4.
REGION_WINDOWS = {name: (270, 330) for name in (
    "r02_hearth", "r03_noel", "r04_window", "r05_bells", "r06_wassail", "r07_holynight", "r08_gloria",
    "r09_faithful")}
REGION_WINDOWS.update({"r01_embers": (120, 240), "r10_return": (120, 240)})


def test_every_region_builds_within_its_length_window(cycle):
    regions, _, _ = cycle
    assert [r.module for r in regions] == list(sorted(REGION_WINDOWS))
    outside = {r.module: round(r.seconds) for r in regions
               if not REGION_WINDOWS[r.module][0] <= r.seconds <= REGION_WINDOWS[r.module][1]}
    assert not outside


def test_cycle_length_is_44_to_46_minutes(cycle):
    regions, doc, _ = cycle
    minutes = sum(r.seconds for r in regions) / 60
    assert 44 < minutes < 46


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


def test_unpitched_drums_take_no_part_in_clashes():
    """A noise drum's written note is only a trigger (its wavetable fixes the sound): C3 on a brush is no clash
    with a Db; the same C3 on a pitched instrument still is."""
    doc = mini_doc("C3@brush ~ ~ ~", "Db4 ~ ~ ~")
    doc["instruments"] = {"brush": {"waveform": "noise", "wavetable": [{"wave": "noise", "note": "A6"}]}}
    assert sc.clash_counts(doc, [(0, 4)]) == [0]
    doc["instruments"]["brush"] = {"waveform": "pulse", "wavetable": [{"wave": "noise", "note": "+24", "frames": 1},
                                                                       {"wave": "pulse", "note": "+0"}]}
    assert sc.clash_counts(doc, [(0, 4)]) == [1]
    assert sc.clash_counts(mini_doc("C4 ~ ~ ~", "D4 ~ ~ ~"), [(0, 4)]) == [0]  # a major second is accepted


def test_silent_ring_modulators_are_not_counted_as_clashes():
    doc = mini_doc("C4 ~ ~ ~", "Db4@mod ~ ~ ~")
    doc["instruments"] = {"mod": {"waveform": "triangle", "wavetable": [{"wave": "none"}]}}
    assert sc.clash_counts(doc, [(0, 4)]) == [0]
    doc["instruments"]["mod"]["wavetable"] = [{"wave": "tri"}]      # an audible voice is counted again
    assert sc.clash_counts(doc, [(0, 4)]) == [1]


def _note(start, end, midi, voice=1):
    return [start, end, midi, voice, "s"]


def test_grid_check_flags_an_off_grid_duration():
    assert sc.check_grid([_note(0, 1.0, 60), _note(1.0, 1.75, 62)]) == []
    problems = sc.check_grid([_note(0, 1.0, 60), _note(1.0, 1.7, 62)])
    assert problems and "off the 0.25-beat grid" in problems[0]


def test_grid_check_accepts_written_swing_and_nothing_between():
    """Swung eighths (18 + 10 frames at 28 frames per beat, idiom.swing) are on the frame grid; a fifth of a beat is
    not."""
    assert sc.check_grid([_note(0, 9 / 14, 60), _note(9 / 14, 1.0, 62), _note(1.0, 1 + 9 / 28, 64)]) == []
    assert sc.check_grid([_note(0, 0.2, 60)])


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


def test_score_minutes_follow_section_tempos():
    doc = mini_doc("C4 ~ ~ ~")
    doc["tempo"] = 60
    doc["timeline"].append({"section": "t", "bars": 1, "tempo": 120, "layers": {}})
    assert abs(sc.score_minutes(doc) - 6 / 60) < 1e-9
    assert any("cycle is" in p for p in sc.check_score(doc, whole_cycle=True))
