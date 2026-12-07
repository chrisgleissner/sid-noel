"""Tests for tools/multisid_report.py: stream decoding, double/echo detection and the envelope model."""

import multisid_report as ms
import numpy as np


def test_decode_carries_registers_across_frames():
    stream = bytes([4, 0x41, 0xFF, 0xFF, 7, 0x10, 0xFF, 0xFE])
    regs = ms.decode(stream, 3)
    assert regs.shape == (3, 250)
    assert [int(regs[f, 4]) for f in range(3)] == [0x41, 0x41, 0x41]
    assert [int(regs[f, 7]) for f in range(3)] == [0, 0, 0x10]


def test_stem_and_carol_spans_split_regions():
    assert ms.stem("e-jingle-12") == "e-jingle" and ms.stem("b-cell") == "b-cell"
    secs = [("e-intro-0", 0, 100), ("e-deck-0", 100, 100), ("h-intro-0", 200, 50)]
    spans = ms.carol_spans(secs)
    assert spans[0][:2] == (1, "Jingle Bells") and spans[0][2] == [(0, 100)]
    assert spans[1][:2] == (1, "Deck the Halls (+ Jingle reprise)") and spans[1][2] == [(100, 200)]
    assert spans[2][2] == [(200, 250)]


def _gates(n, notes):
    g = np.zeros(n, bool)
    pc = np.full(n, -1, np.int8)
    for start, length, p in notes:
        g[start:start + length] = True
        pc[start:start + length] = p
    return g, pc


def test_unison_and_echo_are_found_and_independent_line_is_not():
    n = 250
    notes = [(10, 30, 0), (60, 30, 4), (110, 30, 7), (160, 30, 2), (210, 30, 9)]
    g0, p0 = _gates(n, notes)
    g1, p1 = g0.copy(), p0.copy()                                    # unison copy
    g2, p2 = _gates(n, [(s + 16, ln, p) for s, ln, p in notes[:-1]])   # echo, 16 frames later
    g3, p3 = _gates(n, [(20, 20, 5), (70, 25, 11), (150, 40, 1), (205, 20, 6)])   # independent
    gates = np.zeros((30, n), bool)
    pcs = np.full((30, n), -1, np.int8)
    midis = np.zeros((30, n), np.float32)
    for v, (g, p) in enumerate([(g0, p0), (g1, p1), (g2, p2), (g3, p3)]):
        gates[v], pcs[v] = g, p
        midis[v] = 60 + np.where(p >= 0, p, 0)
    active = gates.sum(axis=1) >= 25
    rel = ms.window_relations(gates, pcs, active, midis)
    kinds = {(a, b): (k, lag) for a, b, k, lag in rel if k != "rhythm"}
    assert kinds[(0, 1)] == ("unison", 0)
    assert kinds[(0, 2)] == ("echo", 16)
    assert not any(3 in (a, b) for a, b in kinds)
    comp = ms.components([(a, b) for a, b in kinds])
    assert len({comp[v] for v in range(4)}) == 2


def test_envelope_decays_after_gate_off_and_holds_sustain():
    n = 200
    gate = np.zeros((30, n), bool)
    gate[0, 10:100] = True
    ad = np.zeros((30, n), np.uint8)
    sr = np.zeros((30, n), np.uint8)
    ad[0] = 0x00                      # attack 2 ms, decay 6 ms
    sr[0] = 0xA3                      # sustain 10/15, release 72 ms
    env = ms.envelope(dict(gate=gate, ad=ad, sr=sr))
    assert abs(env[0, 50] - 10 / 15) < 0.01
    assert env[0, 150] < 0.01
    assert env[1].max() == 0
