"""Tests for tools/multisid_report.py: stream and score parsing, voice state, double/echo detection, the envelope
model, per-region idiom and register counts, filter counts, level statistics and WAV output.

All inputs are tiny synthetic arrays or YAML dicts built in the test. Nothing here renders the reSIDfp emulation.
"""

import json
import wave

import multisid_report as ms
import numpy as np
import pytest
import yaml

FPS = ms.FPS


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


def test_same_rhythm_with_other_pitch_is_rhythm_only_and_octave_copy_is_octave():
    n = 250
    g0, p0 = _gates(n, [(10, 30, 0), (60, 30, 4), (110, 30, 7)])
    gates = np.zeros((30, n), bool)
    pcs = np.full((30, n), -1, np.int8)
    midis = np.zeros((30, n), np.float32)
    gates[0], pcs[0] = g0, p0
    midis[0] = 60 + np.where(p0 >= 0, p0, 0)
    # Voice 1: same gate pattern, other pitch classes, so only a rhythm relation.
    gates[1], pcs[1], midis[1] = g0, (p0 + 5) % 12, midis[0]
    # Voice 2: same pitch classes one octave up, so an octave copy.
    gates[2], pcs[2], midis[2] = g0, p0, midis[0] + 12
    active = gates.sum(axis=1) >= 25
    rel = ms.window_relations(gates, pcs, active, midis)
    assert (0, 1, "rhythm", 0) in rel
    assert (0, 2, "octave", 0) in rel
    assert not any(k == "unison" for _, _, k, _ in rel)


def test_components_merge_connected_voices_only():
    comp = ms.components([(0, 1), (1, 2), (5, 6)])
    assert comp[0] == comp[1] == comp[2]
    assert comp[5] == comp[6] != comp[0]
    assert len({comp[v] for v in range(30)}) == 27      # 30 voices, minus 2 for the triple, minus 1 for the pair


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


# ---------------------------------------------------------------------------------------------------------------------
# Synthetic register streams

def _voice_base(v):
    return (v // 3) * 25 + 7 * (v % 3)


def _stream_bytes(frames):
    """SIDNOEL1 version 1 stream (18-byte header and payload) from frames; each frame is a list of (index, value)."""
    body = bytearray()
    for writes in frames:
        for idx, val in writes:
            body += bytes([idx, val])
        body.append(0xFF)
    header = (b"SIDNOEL1" + bytes([1]) + len(frames).to_bytes(3, "little") + (18).to_bytes(3, "little")
              + len(body).to_bytes(3, "little"))
    return header + bytes(body)


def _master(timeline, **extra):
    doc = {"tempo": 120, "meter": "4/4", "timeline": timeline}
    doc.update(extra)
    return doc


# ---------------------------------------------------------------------------------------------------------------------
# Stream and master parsing

def test_read_stream_returns_payload_and_frame_count(tmp_path):
    path = tmp_path / "t.reu"
    path.write_bytes(_stream_bytes([[(4, 0x41)], []]))
    payload, n = ms.read_stream(path)
    assert n == 2
    assert payload == bytes([4, 0x41, 0xFF, 0xFF])


def test_read_stream_rejects_bad_magic(tmp_path):
    path = tmp_path / "bad.reu"
    path.write_bytes(b"NOTSIDNO" + bytes(20))
    with pytest.raises(ValueError, match="SIDNOEL1"):
        ms.read_stream(path)


def test_decode_stops_at_end_marker_and_leaves_later_frames_empty():
    stream = bytes([4, 0x41, 0xFF, 0xFE, 7, 0x10, 0xFF])
    regs = ms.decode(stream, 3)
    assert int(regs[0, 4]) == 0x41
    assert not regs[1:].any()


def test_decode_stops_at_frame_limit():
    stream = bytes([4, 0x41, 0xFF, 7, 0x10, 0xFF])
    regs = ms.decode(stream, 1)
    assert int(regs[0, 4]) == 0x41 and int(regs[0, 7]) == 0


def test_sections_accumulate_frames_with_per_section_tempo_and_meter():
    doc = _master([
        {"section": "a-0", "bars": 2},
        {"section": "b-0", "bars": 1, "meter": "3/4", "tempo": 60},
        {"section": "c-0", "bars": 1, "meter": {"sig": 3}},
    ])
    (name_a, start_a, fr_a), (name_b, start_b, fr_b), (name_c, start_c, fr_c) = ms.sections(doc)
    assert (name_a, start_a) == ("a-0", 0)
    assert fr_a == round(2 * 4 * 60 * FPS / 120)           # 2 bars of 4/4 at 120 bpm
    assert start_b == start_a + fr_a
    assert fr_b == round(1 * 3 * 60 * FPS / 60)            # 1 bar of 3/4 at 60 bpm
    # Starts are rounded from the unrounded running total, so they can differ by a frame from start + frames.
    assert start_c == round(2 * 4 * 60 * FPS / 120 + 1 * 3 * 60 * FPS / 60)
    assert fr_c == round(1 * 3 * 60 * FPS / 120)           # meter given as {sig: 3}, tempo from the document


def test_voice_arrays_decode_pitch_gate_waveform_test_bit_and_volume():
    n = 3
    regs = np.zeros((n, 250), np.uint8)
    b0 = _voice_base(0)
    fr = 7492                                               # about 440 Hz at the PAL clock
    regs[:, b0] = fr & 0xFF
    regs[:, b0 + 1] = fr >> 8
    regs[:, b0 + 4] = 0x41                                  # pulse, gate on
    regs[0, 24] = 0x0F                                      # SID 1 volume 15
    b1 = _voice_base(4)                                     # SID 2, voice 2
    regs[:, b1 + 4] = 0x49                                  # pulse, gate on, test bit
    va = ms.voice_arrays(regs)
    assert abs(float(va["midi"][0, 0]) - 69) < 0.05
    assert va["gate"][0].all() and va["wave"][0, 0] == 4
    assert va["gate"][4].all() and va["test"][4].all() and not va["test"][0].any()
    assert va["vol"][0, 0] == 15 and va["vol"][1, 0] == 0


def test_pitch_class_marks_pitched_noise_silent_and_test_bit():
    regs = np.zeros((1, 250), np.uint8)
    fr = 7492
    b0 = _voice_base(0)
    regs[0, b0], regs[0, b0 + 1] = fr & 0xFF, fr >> 8
    regs[0, b0 + 4] = 0x41                                  # pitched pulse: A is pitch class 9
    b1 = _voice_base(1)
    regs[0, b1 + 4] = 0x81                                  # noise, gated
    b2 = _voice_base(2)
    regs[0, b2 + 4] = 0x40                                  # waveform without gate: silent
    b3 = _voice_base(3)
    regs[0, b3 + 4] = 0x49                                  # gate and test bit: silent
    regs[0, b3] = fr & 0xFF
    regs[0, b3 + 1] = fr >> 8
    va = ms.voice_arrays(regs)
    assert ms.pitch_class(va, 0)[0] == 9
    assert ms.pitch_class(va, 1)[0] == -2
    assert ms.pitch_class(va, 2)[0] == -1
    assert ms.pitch_class(va, 3)[0] == -1


def test_analyse_and_summarise_lines_count_independent_lines_and_copies():
    n = 250
    regs = np.zeros((n, 250), np.uint8)
    regs[:, 24] = 0x0F                                      # SID 1 volume 15
    regs[:, 49] = 0x0F                                      # SID 2 volume 15
    for v, frames, fr in [(0, range(10, 40), 7492), (1, range(10, 40), 7492),
                          (0, range(60, 90), 8000), (1, range(60, 90), 8000),
                          (3, range(100, 140), 5000)]:
        b = _voice_base(v)
        for f in frames:
            regs[f, b] = fr & 0xFF
            regs[f, b + 1] = fr >> 8
            regs[f, b + 4] = 0x21                           # sawtooth, gate on
            regs[f, b + 5] = 0x00                           # attack 2 ms, decay 6 ms
            regs[f, b + 6] = 0xF0                           # sustain 15/15, release 6 ms
    va = ms.voice_arrays(regs)
    env = ms.envelope(va)
    spans = [(1, "Jingle Bells", [(0, n)])]
    rows = ms.analyse_lines(regs, va, env, spans)
    assert len(rows) == 1 and rows[0]["k"] == 0
    assert rows[0]["lines"].max() == 1                      # voices 0 and 1 form one line, voice 3 is not joined
    assert rows[0]["nv"].max() == 2
    assert rows[0]["kinds"]["unison"] >= 1
    out = ms.summarise_lines(rows, spans)
    assert len(out) == 1
    assert out[0]["region"] == 1 and out[0]["carol"] == "Jingle Bells"
    assert out[0]["lines_med"] == 1.0 and out[0]["le2"] == 1.0
    assert out[0]["voices_p90"] == 2.0
    assert out[0]["sids_med"] == 1.0 and out[0]["le1sid"] == 1.0
    assert out[0]["sid_share"][0] > 0 and out[0]["sid_share"][2] == 0


def test_summarise_lines_skips_carols_without_rows():
    assert ms.summarise_lines([], [(1, "Jingle Bells", [(0, 10)])]) == []


def test_pct_is_nan_for_empty_input():
    assert np.isnan(ms.pct(np.array([], float), 50))
    assert ms.pct(np.array([1.0, 3.0]), 50) == 2.0


# ---------------------------------------------------------------------------------------------------------------------
# Idiom counts from the master score

def _idiom_doc():
    return _master(
        [
            {"section": "e-intro-0", "bars": 1, "layers": {"v1": "melody", "v2": "fill"}},
            {"section": "h-intro-0", "bars": 1, "layers": {"v1": "listy"}},
        ],
        voices=[
            {"id": 1, "instrument": "pad", "patterns": {
                "melody": {"groove": "a b@arp ~ r"},
                "listy": {"groove": [{"inst": "sweep"}, {"inst": "seq", "arp": True, "speed": 2}, "x"]},
            }},
            {"id": 2, "patterns": {"fill": {"groove": "c@noisy (d@lead) -"}}},
        ],
        instruments={
            "pad": {},
            "arp": {"wavetable": {"steps": [{"note": 0}, {"note": 7}], "loop": 0}},
            "sweep": {"filtertable": [{"cutoff": 1}, {"cutoff": 2}]},
            "seq": {"wavetable": {"steps": [{"wave": "saw"}, {"wave": "pulse"}]}},
            "noisy": {"waveform": "noise"},
            "lead": {"pulsetable": {"steps": [1, 2]}, "vibrato": 4, "portamento": 2, "legato": True,
                     "hard_restart": 1, "wavetable": {"steps": [{"ring": 1}]}},
        },
    )


def test_idiom_counts_instruments_and_techniques_per_region():
    rows = {r["region"]: r for r in ms.idiom(_idiom_doc())}
    r1 = rows[1]
    assert r1["instruments"] == 4 and r1["notes"] == 4      # pad, arp, noisy, lead: one note event each
    assert r1["plain"] == 2 and r1["plain_notes"] == 2      # pad and noisy use no pitch technique
    assert r1["arp_loop"] == 1 and r1["arp_loop_notes"] == 1
    assert r1["noise"] == 1 and r1["noise_notes"] == 1
    assert r1["pwm"] == 1 and r1["vibrato"] == 1 and r1["porta"] == 1 and r1["legato"] == 1
    assert r1["hard_restart"] == 1 and r1["ring_sync"] == 1
    assert r1["filter"] == 0 and r1["arp_chords"] == 0
    r2 = rows[2]
    assert r2["instruments"] == 2 and r2["notes"] == 2       # sweep and seq (the plain item "x" is not counted)
    assert r2["filter"] == 1 and r2["filter_dyn"] == 1
    assert r2["wave_seq"] == 1 and r2["attack_prog"] == 1
    assert r2["arp_chords"] == 1 and r2["arp_speeds"] == [2]
    assert rows[3]["instruments"] == 0 and rows[3]["notes"] == 0


def test_idiom_cli_writes_json(tmp_path, capsys):
    master = tmp_path / "master.yaml"
    master.write_text(yaml.safe_dump(_idiom_doc()))
    out = tmp_path / "idiom.json"
    ms.main(["idiom", "unused.reu", str(master), "--json", str(out)])
    data = json.loads(out.read_text())
    assert data[0]["region"] == 1 and data[0]["instruments"] == 4
    ms.main(["idiom", "unused.reu", str(master)])
    printed = json.loads(capsys.readouterr().out)
    assert printed[1]["region"] == 2


# ---------------------------------------------------------------------------------------------------------------------
# Register, filter and level statistics on synthetic frames

def test_filters_counts_routed_filter_frames_and_cutoff():
    regs = np.zeros((40, 250), np.uint8)
    regs[:, 24] = 0x1F                                      # low-pass mode (bit 4), volume 15
    regs[:, 23] = 0x11                                      # resonance 1, voice 1 routed
    regs[:, 22] = 0x40                                      # cutoff high bits: 0x40 << 3 = 512
    regs[0:10, 4] = 0x21                                    # voice 1 gated for a quarter of the frames
    out = ms.filters(regs, [])
    s1 = out[0]
    assert s1["sid"] == 1 and s1["vol_med"] == 15 and s1["vol_min"] == 15 and s1["vol_max"] == 15
    assert s1["gated"] == pytest.approx(0.25)
    assert s1["filtered"] == 1.0 and s1["filtered_of_gated"] == 1.0
    assert s1["fc_med"] == 512 and s1["fc_p10"] == 512 and s1["fc_p90"] == 512
    assert s1["res_med"] == 1
    assert s1["modes"][1] == 1.0 and s1["modes"][2] == 0.0
    silent = out[1]
    assert silent["vol_med"] == 0 and silent["gated"] == 0.0 and silent["filtered"] == 0.0
    assert silent["filtered_of_gated"] == 0.0 and silent["fc_med"] == 0 and silent["modes"] == {}


def _all_region_secs(frames_per_region=4):
    return [(f"{name}-0", frames_per_region * i, frames_per_region) for i, name in enumerate(ms.REGION_FIRST)]


def test_registers_counts_writes_waveforms_and_movement_per_region():
    nreg = 4 * len(ms.REGION_FIRST)
    regs = np.zeros((nreg, 250), np.uint8)
    regs[:, 4] = 0x21                                       # voice 1: sawtooth, gate on in every region
    regs[:, 1] = 0x20                                       # about 480 Hz
    regs[2:4, 0] = 0x10                                     # one frequency low-byte change in region 1
    rows = ms.registers(regs, _all_region_secs())
    r1 = rows[0]
    assert r1["seconds"] == pytest.approx(4 / FPS)
    assert r1["freq_per_s"] == pytest.approx(1 / (4 / FPS))
    assert r1["ctrl_per_s"] == 0.0 and r1["adsr_per_s"] == 0.0
    assert r1["wave_saw"] == 1.0 and r1["wave_pulse"] == 0.0 and r1["wave_noise"] == 0.0
    assert r1["midi_p50"] == pytest.approx(70.5, abs=0.2)
    assert r1["move_pitch"] == 0.5 and r1["move_pw"] == 0.0     # frames 0 and 1 precede the change at frame 2
    assert rows[1]["freq_per_s"] == 0.0


def test_registers_region_without_pitched_gates_has_nan_pitch_range():
    # Regression: a region whose only gated voice is noise has no pitched voice-frames. np.percentile raised
    # IndexError on the empty pitch array, so the pitch range is now NaN for that region.
    nreg = 4 * len(ms.REGION_FIRST)
    regs = np.zeros((nreg, 250), np.uint8)
    regs[:, 4] = 0x81                                       # noise, gate on
    rows = ms.registers(regs, _all_region_secs())
    assert rows[0]["wave_noise"] == 1.0
    assert np.isnan(rows[0]["midi_p05"]) and np.isnan(rows[0]["midi_p50"]) and np.isnan(rows[0]["midi_p95"])


def test_level_stats_shares_gated_cells_and_low_cells():
    rate = 48000
    t = np.arange(2 * rate) / rate
    sig = np.zeros((10, 2 * rate), np.float32)
    sig[0] = 0.5 * np.sin(2 * np.pi * 440 * t)              # loud in both seconds
    sig[1, :rate] = 0.5 * np.sin(2 * np.pi * 660 * t[:rate])
    sig[1, rate:] = 0.005 * np.sin(2 * np.pi * 660 * t[rate:])   # 40 dB below SID 1 in second 2
    gates = np.zeros((10, 2), bool)
    gates[0] = gates[1] = True
    st = ms.level_stats(sig, gates)
    assert st["gated_cells"] == 4
    assert st["low_cells"] == 1                             # SID 2 in second 2 is below -20 dB of the loudest SID
    assert st["share"][0] > st["share"][1] > 0 and st["share"][2] == pytest.approx(0, abs=1e-9)
    assert sum(st["share"]) == pytest.approx(1.0)
    assert len(st["db"]) == 10 and st["db"][0] == pytest.approx(st["db"][0])
    assert st["db"][0] > st["db"][1]                        # SID 1 is the loudest in both seconds, SID 2 is silent


def test_level_stats_stereo_pan_and_correlation_for_one_sid():
    rate = 48000
    t = np.arange(rate) / rate
    sig = np.zeros((10, rate), np.float32)
    sig[0] = 0.5 * np.sin(2 * np.pi * 440 * t)              # SID 1 panned 1.0 left, 0.4 right in the soft config
    gates = np.ones((10, 1), bool)
    st = ms.level_stats(sig, gates)
    assert st["corr"] == pytest.approx(1.0, abs=1e-6)       # L and R are the same waveform scaled
    assert st["lr_db"] == pytest.approx(10 * np.log10(1 / 0.4 ** 2), abs=0.05)
    assert np.isnan(st["corr_hard"])                        # hard pan sends SID 1 only to L: R is silent, so NaN
    assert st["mix_peak"] > 0.4


def test_write_wav_normalises_and_writes_mono_and_stereo(tmp_path):
    rate = 48000
    x = 0.25 * np.sin(np.linspace(0, 2 * np.pi * 10, 4800)).astype(np.float32)
    mono = tmp_path / "mono.wav"
    ms.write_wav(mono, x)
    with wave.open(str(mono)) as w:
        assert w.getnchannels() == 1 and w.getframerate() == rate and w.getnframes() == 4800
        samples = np.frombuffer(w.readframes(4800), np.int16)
    assert int(np.abs(samples).max()) == int(0.89 * 32767)

    stereo = tmp_path / "stereo.wav"
    ms.write_wav(stereo, np.stack([x, -x]))
    with wave.open(str(stereo)) as w:
        assert w.getnchannels() == 2 and w.getnframes() == 4800
