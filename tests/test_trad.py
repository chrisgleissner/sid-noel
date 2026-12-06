"""Accompaniment helpers of music/trad.py: durations add up and the pitches follow the chords."""

from fractions import Fraction as F

import pytest
import trad
from arrange import midi


def toks(line):
    out = []
    for t in line.split():
        n, d = t.rsplit(":", 1)
        out.append((n, F(d)))
    return out


def total(line):
    return sum(d for _, d in toks(line))


def test_bass_pattern_root_and_fifth():
    line = trad.bass_pattern("C:2 G7/B:2", pattern=("R", "5"))
    assert [n for n, _ in toks(line)] == ["C2", "G2", "B2", "D3"]  # root, fifth; the slash bass B then its chord's fifth D
    assert total(line) == 4


def test_bass_pattern_rests_holds_and_remainder():
    assert toks(trad.bass_pattern("C:3", pattern=("R", "-", "~"))) == [("C2", F(1)), ("r", F(2))]
    line = trad.bass_pattern("C:2.5 r:1", inst="b")
    assert toks(line) == [("C2@b", F(1)), ("C2@b", F(3, 2)), ("r", F(1))]
    assert total(line) == F(7, 2)
    assert "@b" in line and "r@b" not in line


def test_bass_pattern_octave_and_third():
    names = [n for n, _ in toks(trad.bass_pattern("Am:3", pattern=("R", "8", "3")))]
    assert midi(names[1]) - midi(names[0]) == 12
    assert (midi(names[2]) - midi(names[0])) % 12 == 3  # A minor third (C)
    maj = [n for n, _ in toks(trad.bass_pattern("C:2", pattern=("R", "3")))]
    assert (midi(maj[1]) - midi(maj[0])) % 12 == 4


def test_broken_chord_length_and_rest():
    line = trad.broken("C:2 r:1 G:1", (0, 1, 2), "C3", "C5")
    assert total(line) == 4
    first = [midi(n) for n, _ in toks(line)[:4]]
    assert first[0] < first[1] < first[2]
    assert ("r", F(1)) in toks(line)


def test_broken_unit_remainder_goes_to_last_note():
    line = trad.broken("C:1.25", (0,), "C3", "C5", unit=F(1, 2))
    assert [d for _, d in toks(line)] == [F(1, 2), F(3, 4)]


def test_afterbeats_waltz_strums_on_beats_two_and_three():
    line = trad.afterbeats("C:3 G:3", [1, 2], "C3", "C5", inst="p")
    assert total(line) == 6
    t = toks(line)
    assert sum(1 for n, _ in t if n.startswith("ARP") and n.endswith("@p")) == 4
    assert t[0] == ("r", F(1))                      # beat one is a rest
    assert not any(a[0] == "r" and b[0] == "r" for a, b in zip(t, t[1:]))  # rests are merged


def test_afterbeats_rest_chord_and_cut_strum():
    line = trad.afterbeats("C:1.25 r:1.75", [0], "C3", "C5", length=F(1, 2), bar=2)
    assert total(line) == 3
    assert any(n.startswith("ARP") for n, _ in toks(line))


def test_chorale_parts_cover_progression():
    parts = trad.chorale("C:2 G:2", 2, "C3", "C5")
    assert len(parts) == 2
    assert all(total(p) == 4 for p in parts)
    avoid = ["C4:2 G3:2"]
    again = trad.chorale("C:2 G:2", 2, "C3", "C5", avoid=avoid)
    assert len(again) == 2 and all(total(p) == 4 for p in again)


def test_chorale_rhythm_and_instrument():
    inner = trad.chorale("C:2 G:2", 2, "C3", "C5", rhythm=[[1, 1]], inst="o")
    assert all("@o" in p for p in inner)


def test_drums_pattern_repeats_and_clips():
    line = trad.drums("x.x.", 2)
    assert toks(line) == [("C3", F(1, 4)), ("r", F(1, 4))] * 4
    clipped = trad.drums("x", F(5, 8), unit=F(1, 4), inst="d", note="D3")
    assert total(clipped) == F(5, 8)
    assert toks(clipped)[-1] == ("D3@d", F(1, 8))


def test_merge_rests():
    assert trad._merge_rests("r:1 r:1/2 C4:1 r:1 D4:1") == "r:3/2 C4:1 r:1 D4:1"


def test_echo_line_delays_and_cuts():
    assert trad.echo_line("C4:1 D4:1", 1, total=2) == "r:1 C4:1"
    assert total(trad.echo_line("C4:1 D4:1", 1)) == 2


def test_staccato_shortens_notes_and_keeps_length():
    line = trad.staccato("C4:2 r:1 D4:1/4 E4:1")
    assert toks(line) == [("C4", F(3, 2)), ("r", F(1, 2)), ("r", F(1)), ("D4", F(1, 4)), ("E4", F(3, 4)), ("r", F(1, 4))]
    assert total(line) == F(17, 4)


@pytest.mark.parametrize("keep", [F(1, 2), F(1)])
def test_staccato_keep(keep):
    line = trad.staccato("C4:2", keep)
    assert toks(line)[0] == ("C4", 2 * keep)
