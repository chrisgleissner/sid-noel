"""tools/check_attacks.py: harsh note starts in a register stream, and the cases it accepts."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_attacks as C  # noqa: E402
from test_render_fidelity import build_reu  # noqa: E402


def state(ctl, ad=0x09, pw=0x800, route=0, vol=15, frames=4):
    st = np.zeros((frames, 250), np.uint8)
    st[1:, 4] = ctl            # voice 1: gate rises at frame 1
    st[:, 5] = ad
    st[:, 2], st[:, 3] = pw & 255, pw >> 8
    st[:, 23] = route
    st[:, 24] = vol
    return st


def test_saw_noise_and_narrow_pulse_at_attack_zero_are_harsh():
    assert C.harsh_attacks(state(0x21)) == [(1, 1)]
    assert C.harsh_attacks(state(0x81)) == [(1, 1)]
    assert C.harsh_attacks(state(0x41, pw=0x200)) == [(1, 1)]
    assert C.harsh_attacks(state(0x41, pw=0xF00)) == [(1, 1)]   # narrow from the other side


def test_accepted_note_starts():
    assert C.harsh_attacks(state(0x11)) == []                    # triangle
    assert C.harsh_attacks(state(0x41, pw=0x800)) == []          # square
    assert C.harsh_attacks(state(0x21, ad=0x19)) == []           # attack 1
    assert C.harsh_attacks(state(0x21, route=1)) == []           # filtered
    assert C.harsh_attacks(state(0x21, vol=5)) == []             # quiet SID


def test_cli_reports_and_fails(tmp_path, capsys):
    frames = [[(5, 0x09), (24, 15)], [(4, 0x21)], [], [(4, 0x20)], [(4, 0x21)], []]
    build_reu(frames, tmp_path / "t.reu")
    score = tmp_path / "m.yaml"
    score.write_text("voices:\n- id: 1\n  name: lead\n")
    assert C.main([str(tmp_path / "t.reu"), "--score", str(score)]) == 1
    out = capsys.readouterr().out
    assert "lead" in out and "2 harsh note starts" in out
    build_reu([[(5, 0x19), (24, 15)], [(4, 0x21)], []], tmp_path / "ok.reu")
    assert C.main([str(tmp_path / "ok.reu"), "--score", str(tmp_path / "none.yaml")]) == 0
