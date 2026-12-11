"""Score interface of the Ultimate Audio sampler (music/digi.py) and the bank layout (tools/digi_bank.py)."""
import json
from fractions import Fraction as F

import digi as D
import digi_bank as bank
import expr
import pytest


@pytest.fixture
def sched():
    return D.Schedule(D.TEST_SAMPLES)


def piece_with_blocks():
    piece = expr.Piece(44)
    a = piece.block("a", 4)
    b = piece.block("b", 4).tempo((1, 48))
    return piece, a, b


# --- rate math ---------------------------------------------------------------------------------------------------

def test_period_follows_the_c64u_formula():
    assert D.period(391, 8) == 392.5          # issue 265: 392.5 ticks at divider 391, 8-bit
    assert D.period(128, 16) == 130.0          # 130 ticks at divider 128, 16-bit
    assert D.rate(283, 8) == pytest.approx(21968, abs=1)   # c64bridge streaming.md table, C64U 8-bit
    assert D.rate(283, 16) == pytest.approx(21930, abs=1)
    assert D.rate(141, 8) == pytest.approx(43860, abs=1)


@pytest.mark.parametrize("bits", [8, 16])
@pytest.mark.parametrize("divider", [100, 141, 283, 1000, 4000])
def test_divider_for_rate_inverts_rate(divider, bits):
    assert D.divider_for_rate(D.rate(divider, bits), bits) == divider


def test_divider_range_is_enforced():
    with pytest.raises(ValueError, match="outside"):
        D.divider_for_rate(200_000, 8)
    with pytest.raises(ValueError, match="outside"):
        D.divider_for_rate(10, 16)
    with pytest.raises(ValueError, match="bits"):
        D.fetch_ticks(12)


def test_note_repitches_through_the_divider(sched):
    unity = sched.add(0, "test_bell")
    up = sched.add(0, "test_bell", note=81)            # one octave above the root (69)
    assert D.rate(up.divider, 16) / D.rate(unity.divider, 16) == pytest.approx(2.0, rel=0.005)     # the divider is an integer: at most 0.5/140 off
    with pytest.raises(ValueError, match="root"):
        sched.add(0, "test_noise", note=60)


# --- register sequences ------------------------------------------------------------------------------------------

def test_a_hit_writes_control_zero_every_register_control_then_volume_and_pan(sched):
    h = sched.add(10, "test_bell", vol=40, pan=3, voice=2)
    writes = D.start_writes(h, 0x1C00000)
    b = 2 * 32
    assert writes[0] == (b + D.CONTROL, 0)                          # a finished one-shot only restarts after idle
    assert [o for o, _ in writes].count(b + D.CONTROL) == 2
    assert writes[-3] == (b + D.CONTROL, 0x11) and writes[-2] == (b + D.VOLUME, 40) and writes[-1] == (b + D.PAN, 3)
    values = dict(D.start_writes(h, 0x1C12345))
    assert [values[b + D.REPEAT_A + i] for i in range(3)] == [0xFF] * 3 and [values[b + D.REPEAT_B + i] for i in range(3)] == [0xFF] * 3
    assert values[b + D.VOLUME] == 40 and values[b + D.PAN] == 3
    assert [values[b + D.START + i] for i in range(4)] == [0x01, 0xC1, 0x23, 0x45]        # 25-24, 23-16, 15-8, 7-0
    assert [values[b + D.LENGTH + i] for i in range(3)] == list(h.length.to_bytes(3, "big"))
    assert [values[b + D.DIVIDER + i] for i in range(2)] == list(h.divider.to_bytes(2, "big"))
    assert values[b + D.CONTROL] == 0x11                           # enable, 16-bit


def test_8bit_control_and_loop_registers(sched):
    h = sched.add(0, "test_tone", fade=20, voice=1)
    values = dict(D.start_writes(h, 0x1C00000))
    assert values[32 + D.CONTROL] == 0x03                           # enable + repeat, 8-bit
    assert [values[32 + D.REPEAT_B + i] for i in range(3)] == list((2205 - 1).to_bytes(3, "big"))
    assert [values[32 + D.REPEAT_A + i] for i in range(3)] == [0, 0, 0]


def test_stop_is_control_zero_and_volume_zero():
    assert D.stop_writes(3) == [(96 + D.CONTROL, 0), (96 + D.VOLUME, 0)]


def test_a_looped_sample_needs_a_fade(sched):
    with pytest.raises(ValueError, match="loops"):
        sched.add(0, "test_tone")


def test_argument_ranges(sched):
    for kw in ({"vol": 0}, {"vol": 64}, {"pan": 16}, {"voice": 7}, {"fade": 0}):
        with pytest.raises(ValueError):
            sched.add(0, "test_noise", **kw)
    with pytest.raises(ValueError):
        sched.add(-1, "test_noise")
    with pytest.raises(KeyError, match="unknown"):
        sched.add(0, "nope")


def test_fade_ramps_the_volume_to_zero_then_stops(sched):
    sched.add(100, "test_bell", vol=40, fade=10)
    ev = sched.events({"test_bell": 0x1C00000})
    vols = [dict(ev[f]).get(D.VOLUME) for f in range(101, 110)]
    assert vols[0] == 36 and all(a >= b for a, b in zip(vols, vols[1:])) and vols[-1] > 0
    assert (D.CONTROL, 0) in ev[110] and (D.VOLUME, 0) in ev[110]


def test_in_one_frame_stops_come_before_starts(sched):
    first = sched.add(0, "test_noise", voice=0)
    sched.add(first.end, "test_noise", voice=0)
    ev = sched.events({"test_noise": 0x1C00000})[first.end]
    assert ev[:2] == [(D.CONTROL, 0), (D.VOLUME, 0)] and (D.CONTROL, 1) in ev   # the old hit stops, then the new one starts


# --- allocation --------------------------------------------------------------------------------------------------

def test_round_robin_over_the_voices(sched):
    hits = [sched.add(100 * k, "test_noise") for k in range(9)]
    assert [h.voice for h in sched.finalize()] == [0, 1, 2, 3, 4, 5, 6, 0, 1]
    assert [h.frame for h in hits] == sorted(h.frame for h in hits)


def test_calling_order_does_not_change_allocation(sched):
    late = sched.add(500, "test_noise")
    early = sched.add(0, "test_noise")
    sched.finalize()
    assert (early.voice, late.voice) == (0, 1)


def test_a_sounding_voice_is_not_stolen(sched):
    long = [sched.add(0, "test_bell") for _ in range(7)]
    sched.finalize()
    assert sorted(h.voice for h in long) == list(range(7))
    sched.add(1, "test_bell")
    with pytest.raises(ValueError, match="all 7 sampler voices"):
        sched.finalize()


def test_a_free_voice_is_reused_after_its_hit_ends(sched):
    first = sched.add(0, "test_noise", voice=0)
    second = sched.add(first.end, "test_noise")
    sched.finalize()
    assert second.voice == 1 or second.voice == 0       # round robin continues; voice 0 is free again
    third = [sched.add(first.end + 1, "test_noise") for _ in range(6)]
    sched.finalize()
    assert len({h.voice for h in third + [second]}) == 7


def test_a_pinned_hit_cuts_the_one_still_sounding(sched):
    a = sched.add(0, "test_bell", voice=3)
    b = sched.add(10, "test_noise", voice=3)
    sched.finalize()
    assert a.end == 10 and b.voice == 3
    ev = sched.events({"test_bell": 0x1C00000, "test_noise": 0x1C10000})
    assert (96 + D.CONTROL, 0) in ev[10]


# --- time --------------------------------------------------------------------------------------------------------

def test_frame_of_a_beat_follows_block_start_and_tempo_changes():
    piece, a, b = piece_with_blocks()
    assert D.block_start_frame(a) == 0
    assert D.block_start_frame(b) == 4 * 4 * 44
    assert D.frame_in_block(b, 0) == 0
    assert D.frame_in_block(b, 4) == 4 * 44            # bar 0 at 44 frames per beat, bar 1 at 48
    assert D.frame_in_block(b, F(1, 2)) == 22
    with pytest.raises(ValueError, match="outside"):
        D.frame_in_block(b, 16)


def test_tempo_change_in_bar_one_is_used_for_beats_in_that_bar():
    piece, a, b = piece_with_blocks()
    # block b: bar 0 at 44 frames per beat (4 beats = 176 frames), bar 1 at 48
    assert D.frame_in_block(b, 4) == 176
    assert D.frame_in_block(b, 5) == 176 + 48
    assert D.frame_in_block(b, 8) == 176 + 4 * 48


def test_digi_uses_the_block_start():
    piece, a, b = piece_with_blocks()
    D.reset()
    D.SCHEDULE.library = D.TEST_SAMPLES
    try:
        h = D.digi(b, 4, "test_noise", vol=20, pan=15)
        assert h.frame == D.block_start_frame(b) + 176 and h.vol == 20 and h.pan == 15
    finally:
        D.reset()
        D.SCHEDULE.library = None


# --- song boundaries and emit ------------------------------------------------------------------------------------

def test_a_hit_sounding_across_a_song_start_is_refused(sched):
    h = sched.add(90, "test_bell")                     # about 35 frames long
    sched.finalize()
    with pytest.raises(ValueError, match="song boundary at frame 100"):
        D.check_boundaries(sched.hits, [0, 100], 1000)
    D.check_boundaries(sched.hits, [0, 200], 1000)
    assert h.end >= 100


def test_the_wrap_counts_as_a_boundary(sched):
    sched.add(990, "test_bell")
    sched.finalize()
    with pytest.raises(ValueError, match="song boundary at frame 1000"):
        D.check_boundaries(sched.hits, [0], 1000)


def test_song_starts_come_from_the_block_indices():
    piece, a, b = piece_with_blocks()
    total = 704 + 4 * 44 + 3 * 4 * 44 + 0 * 48           # block b: bars 0, 2, 3 at 44 and bar 1 at 48
    total = 704 + 3 * 176 + 4 * 48
    assert D.song_starts(piece, [1]) == ([0, 704], total)
    assert D.song_starts(piece, []) == ([0], total)


def test_the_harness_emit_writes_events_hits_and_the_bank(tmp_path, sched):
    piece, a, b = piece_with_blocks()
    sched.add(D.block_start_frame(a) + 10, "test_noise", pan=1)
    sched.add(D.block_start_frame(b) + 5, "test_bell", note=72)
    doc = D.emit_harness(tmp_path, "master.yaml", piece, [0, 1], sched)
    saved = json.loads((tmp_path / "digi.json").read_text())
    assert saved == json.loads(json.dumps(doc))
    assert saved["songs"] == [0, 704] and set(saved["samples"]) == {"test_bell", "test_noise"}
    manifest, data = bank.read(tmp_path)
    assert manifest["base"] == bank.BANK_BASE and len(data) == manifest["size"]
    first = saved["hits"][0]
    assert first["address"] == bank.SAMPLER_REU_BASE + saved["samples"][first["sample"]]["offset"]
    # the events carry exactly the start writes of the hit at its frame
    assert [0, 0x01] in saved["events"]["10"] and [4, 1] in saved["events"]["10"]


def test_emit_refuses_a_hit_across_a_song_start(tmp_path, sched):
    piece, a, b = piece_with_blocks()
    sched.add(704 - 5, "test_bell")
    with pytest.raises(ValueError, match="song boundary"):
        D.emit_harness(tmp_path, "master.yaml", piece, [0, 1], sched)


def test_the_harness_emit_without_hits_removes_stale_files(tmp_path, sched):
    piece, a, b = piece_with_blocks()
    for name in ("digi.json", "digi-bank.json", "digi-bank.bin"):
        (tmp_path / name).write_text("old")
    assert D.emit_harness(tmp_path, "master.yaml", piece, [0], sched) is None
    assert not list(tmp_path.iterdir())


def test_a_region_audition_writes_its_own_file(tmp_path, sched):
    piece, a, b = piece_with_blocks()
    sched.add(0, "test_noise")
    D.emit_harness(tmp_path, "region-03.yaml", piece, [0], sched)
    assert (tmp_path / "region-03.digi.json").exists()


# --- the score (SIDWave sampler block and voices) ----------------------------------------------------------------

def scored(hits, song_blocks=(0,)):
    """(document, piece, schedule) after add_to_score; block a has two sections of 2 bars (44 frames per beat),
    block b is the same grid with bar 1 at 48 frames per beat. `hits` is a list of Schedule.add calls (frame, name, kw)."""
    piece, a, b = piece_with_blocks()
    a.section_log = [("a-0", 0, 2), ("a-1", 2, 2)]
    b.section_log = [("b-0", 0, 1), ("b-1", 1, 1), ("b-2", 2, 2)]
    doc = {"voices": [], "timeline": [{"section": n, "bars": k, "layers": {}} for n, k in
                                       (("a-0", 2), ("a-1", 2), ("b-0", 1), ("b-1", 1), ("b-2", 2))]}
    sched = D.Schedule()
    for frame, name, kw in hits:
        sched.add(frame, name, **kw)
    D.add_to_score(doc, piece, list(song_blocks), sched)
    return doc, piece, sched


def test_hits_become_a_sampler_block_voices_and_groove_notes():
    doc, _, sched = scored([(352 + 8, "sleigh_shake1", dict(vol=30, pan=3)),
                            (400, "bell_f3", dict(vol=20, note=65, voice=4)),
                            (800, "choir_ooh", dict(vol=24, fade=44))])
    assert doc["sidwave"] == 1.7
    sampler = doc["sampler"]
    assert sampler["target"] == "c64u" and sampler["bank"] == {"base": bank.BANK_BASE, "load": "external"}
    assert list(sampler["defs"]) == ["bell_f3", "choir_ooh", "sleigh_shake1"]          # bank order: by name
    lib = D.SAMPLES
    assert sampler["defs"]["bell_f3"]["root"] == "F3-3c" and sampler["defs"]["bell_f3"]["bits"] == lib["bell_f3"].bits
    assert sampler["defs"]["sleigh_shake1"] == {"file": "samples/sleigh_shake1.wav", "bits": 8, "rate": 32000.0}
    voices = {v["id"]: v for v in doc["voices"]}
    # one score voice per hardware voice, owning exactly that voice
    assert {v["id"]: v["sampler"] for v in doc["voices"]} == {f"u{h.voice + 1}": h.voice for h in sched.hits}
    layers = {e["section"]: e["layers"] for e in doc["timeline"]}
    unpitched = voices["u1"]["patterns"][layers["a-1"]["u1"]]
    assert layers["a-1"]["u1"] == "hits_a_1"
    note = next(n for n in unpitched["groove"] if n != "-")
    assert note == {"note": "C3", "kitNote": True, "len": unpitched["length"], "inst": "sample:sleigh_shake1", "vol": 30, "pan": 3}
    # the hit is exactly 8 frames into section a-1 (176 frames in): rests before it, one grid step per entry
    assert unpitched["groove"].index(note) * unpitched["length"] * 44 == pytest.approx(8)
    pitched = next(n for v in doc["voices"] for p in v["patterns"].values() for n in p["groove"] if n != "-" and n.get("note") == "F4")
    assert "kitNote" not in pitched and pitched["vol"] == 20
    ramp = next(n for v in doc["voices"] for p in v["patterns"].values() for n in p["groove"] if n != "-" and isinstance(n["vol"], dict))
    assert ramp["vol"] == {"from": 24, "to": 0} and ramp["len"] == 1.0                 # the fade (44 frames) is one beat


def test_a_fade_that_crosses_the_end_of_its_section_is_refused():
    with pytest.raises(ValueError, match="crosses the end of section a-0"):
        scored([(340, "choir_ooh", dict(fade=44))])


def test_a_hit_across_a_song_start_is_refused_in_the_score_too():
    with pytest.raises(ValueError, match="song boundary"):
        scored([(704 - 5, "bell_f3", {})], song_blocks=(0, 1))


def test_no_hits_leave_the_document_alone():
    piece, a, b = piece_with_blocks()
    doc = {"voices": [], "timeline": []}
    assert D.add_to_score(doc, piece, [0], D.Schedule()) is None and doc == {"voices": [], "timeline": []}


def test_a_non_integer_note_has_no_score_name():
    with pytest.raises(ValueError, match="whole MIDI number"):
        D.midi_name(60.5)
    assert [D.midi_name(n) for n in (60, 69, 61)] == ["C4", "A4", "C#4"]


def test_emit_writes_the_hit_manifest_only(tmp_path):
    piece, a, b = piece_with_blocks()
    sched = D.Schedule()
    sched.add(D.block_start_frame(a) + 10, "sleigh_shake1", pan=1)
    doc = D.emit(tmp_path, "master.yaml", piece, [0, 1], sched)
    saved = json.loads((tmp_path / "digi.json").read_text())
    assert saved == json.loads(json.dumps(doc)) and "events" not in saved and saved["songs"] == [0, 704]
    assert saved["hits"][0]["frame"] == 10 and sorted(p.name for p in tmp_path.iterdir()) == ["digi.json"]
    assert D.emit(tmp_path, "master.yaml", piece, [0], D.Schedule()) is None and not list(tmp_path.iterdir())


# --- sample data -------------------------------------------------------------------------------------------------

def test_pcm_formats_and_zero_tail():
    eight = D.pcm(D.TEST_SAMPLES["test_noise"])
    sixteen = D.pcm(D.TEST_SAMPLES["test_bell"])
    assert len(eight) == 5512 + 64 and eight[-64:] == bytes(64)
    assert len(sixteen) == 2 * (17640 + 64) and sixteen[-128:] == bytes(128)
    assert max(abs(v - 256 if v > 127 else v) for v in eight) <= 127


def test_gain_that_clips_is_refused():
    with pytest.raises(ValueError, match="clips"):
        D.pcm(D.Sample(None, synth="bell", gain=1.5))


def test_a_wav_file_is_loaded_resampled_and_quantised(tmp_path, monkeypatch):
    import wave

    import numpy as np
    t = np.arange(4410) / 44100.0
    with wave.open(str(tmp_path / "tone.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(44100)
        mono = (np.sin(2 * np.pi * 441 * t) * 16000).astype("<i2")
        w.writeframes(np.stack([mono, mono], axis=1).tobytes())
    monkeypatch.setattr(D, "SAMPLES_DIR", tmp_path)
    sample = D.Sample("tone.wav", bits=8, rate=22050.0)
    data = D.pcm(sample)
    assert abs(len(data) - (2205 + 64)) <= 2 and max(data[:2205]) > 50


def test_bank_layout_pages_and_bounds():
    entries, end = bank.layout([("a", 100), ("b", 256), ("c", 257)])
    assert entries == {"a": 0xC00000, "b": 0xC00100, "c": 0xC00200} and end == 0xC00400
    with pytest.raises(ValueError, match="fit between"):
        bank.layout([("big", 0x400001)])
    assert bank.layout([("fits", 0x400000)])[1] == bank.BANK_END


def test_bank_check_and_place(tmp_path):
    entries, data = bank.pack([("a", b"\x01" * 300)])
    samples = {"a": {**entries["a"], "bits": 8}}
    bank.write(tmp_path, samples, data)
    manifest, read = bank.read(tmp_path)
    assert read == data and manifest["samples"]["a"]["offset"] == 0xC00000
    image = bank.place(b"x" * 1000, manifest, data, music_end=0x97_0000)
    assert len(image) == 0xC00000 + len(data) and image[0xC00000] == 1
    with pytest.raises(ValueError, match="past the sample bank"):
        bank.place(b"", manifest, data, music_end=0xC00001)
    with pytest.raises(ValueError, match="longer than"):
        bank.place(bytes(0xC00001), manifest, data, music_end=0)
    bad = dict(manifest, base=0xC10000)
    with pytest.raises(ValueError, match="is not"):
        bank.check(bad, data)
    assert bank.read(tmp_path / "missing") == (None, b"")


def test_the_real_library_loads_and_fits_the_bank():
    assert len(D.SAMPLES) >= 28 and "piano_c4" in D.SAMPLES and not set(D.SAMPLES) & set(D.TEST_SAMPLES)
    assert D.note_number("C4") == 60 and D.note_number("G#5") == 80 and D.note_number("F3") == 53
    assert D.SAMPLES["piano_c4"].root == pytest.approx(60.03)
    assert D.SAMPLES["choir_ooh"].loop == (33687, 78282) and D.SAMPLES["crackle"].root is None
    blocks = [(n, D.pcm(s)) for n, s in D.SAMPLES.items()]
    entries, data = bank.pack(blocks)
    assert len(data) < 4 * 1024 * 1024
    for n, s in D.SAMPLES.items():
        b = D.pcm(s)
        assert len(b) == (s.bits // 8) * D.sample_count(s) and b[-8:] == bytes(8)


def test_library_samples_play_through_the_score_interface():
    sched = D.Schedule()
    h = sched.add(0, "piano_c4", vol=30, pan=4, note=64)
    assert D.rate(h.divider, 16) > D.rate(D.divider_for_rate(22050, 16), 16)
    sched.add(0, "choir_ooh", fade=100)
    sched.finalize()


def test_a_loop_must_end_inside_the_sample(sched):
    h = sched.add(0, "test_tone", fade=20, voice=1)
    h.loop = (0, h.length)                                           # repeat B equal to the length plays past the end
    with pytest.raises(ValueError, match="loop"):
        D.start_writes(h, 0x1C00000)
