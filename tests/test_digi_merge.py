"""Merging sampler records into a SIDNOEL stream (tools/digi_merge.py), and the readers that must accept them."""
import json
import zlib

import decode_stream
import digi_merge as dm
import pytest
import seek_table as st
import stream_checks as sk
from fixtures import synth


def image(n=60):
    frames = [[(i, (i * 7) & 0x7F) for i in range(250)]]
    frames += [[(0, k & 0x7F)] if k % 3 else [] for k in range(1, n)]
    return synth.make_image(frames), frames


EVENTS = {"3": [[1, 40], [2, 3], [0, 1]], "10": [[0, 0], [1, 0]], "11": [[33, 9]]}


def test_merge_round_trip_keeps_the_sid_writes_and_adds_the_sampler_writes():
    img, frames = image()
    out = dm.merge(img, EVENTS)
    _, _, stream, nframes = dm.read_image(out)
    parsed, wrapped = dm.parse_stream(stream)
    assert wrapped and nframes == len(parsed) == len(frames)
    for f, (rec, orig) in enumerate(zip(parsed, frames)):
        assert [r for r in rec if r[0] != 0xFD] == orig                        # SID writes are untouched
        assert [r[1:] for r in rec if r[0] == 0xFD] == [tuple(w) for w in EVENTS.get(str(f), [])]


def test_header_is_version_2_with_checksum_and_build_id():
    img, _ = image()
    out = dm.merge(img, EVENTS)
    _, offset, stream, _ = dm.read_image(out)
    assert out[8] == 2 and out[24] == sum(stream) & 255
    assert int.from_bytes(out[25:29], "little") == zlib.crc32(stream)
    assert int.from_bytes(out[15:18], "little") == len(stream) and offset == 0x100000
    assert sk.check_image(out) == []


def test_merge_is_idempotent_and_replaces_old_records():
    img, _ = image()
    once = dm.merge(img, EVENTS)
    assert dm.merge(once, EVENTS) == once
    assert dm.merge(once, {"5": [[4, 4]]}) != once
    assert dm.merge(once, {}) == dm.merge(img, {})


def test_a_version_1_stream_still_decodes_and_checks(tmp_path):
    img, frames = image()
    assert img[8] == 1 and sk.check_image(img) == []
    (tmp_path / "v1.reu").write_bytes(img)
    s = decode_stream.decode(tmp_path / "v1.reu")
    assert s.nframes == len(frames) and not any(s.sampler)


def test_decode_stream_exposes_sampler_writes(tmp_path):
    img, frames = image()
    out = dm.merge(img, EVENTS)
    path = tmp_path / "v2.reu"
    path.write_bytes(out)
    s = decode_stream.decode(path)
    assert s.nframes == len(frames) and not s.bad_index and s.wrap_marker
    assert s.sampler[3] == [(1, 40), (2, 3), (0, 1)] and s.sampler[10] == [(0, 0), (1, 0)] and s.sampler[4] == []
    v1 = tmp_path / "v1.reu"
    v1.write_bytes(img)
    assert decode_stream.decode(v1).nframes == len(frames)
    # the SID state is the same with and without the sampler records
    assert (s.state == decode_stream.decode(v1).state).all()


def test_checker_counts_sampler_records_and_flags_a_v1_stream_with_them():
    img, _ = image()
    out = dm.merge(img, EVENTS)
    parsed = sk.parse_stream(dm.read_image(out)[2])
    assert parsed.sampler[3] == [(1, 40), (2, 3), (0, 1)] and parsed.problems == []
    v1 = bytearray(out)
    v1[8] = 1
    assert any("version 1 stream holds sampler" in p for p in sk.check_image(bytes(v1)))
    bad = dm.merge(img, {})
    stream = bytearray(dm.read_image(bad)[2])
    stream[stream.index(0xFF):stream.index(0xFF)] = bytes([0xFD, 0xE0, 1])
    assert any("outside $00-$DF" in p for p in sk.parse_stream(bytes(stream)).problems)
    assert any("ends inside a sampler record" in p for p in sk.parse_stream(bytes([0xFD, 1])).problems)


def test_the_wrap_token_stays_last_and_the_stream_wraps():
    img, frames = image()
    out = dm.merge(img, {"59": [[0, 0]]})                      # sampler record in the last frame, before its $FF
    stream = dm.read_image(out)[2]
    assert stream[-1] == 0xFE and stream[-2] == 0xFF and stream[-5:-2] == bytes([0xFD, 0, 0])
    assert dm.parse_stream(stream)[1] is True


def test_bad_events_are_refused():
    img, _ = image()
    for events in ({"60": [[0, 0]]}, {"-1": [[0, 0]]}, {"1": [[0xE0, 0]]}, {"1": [[0, 256]]}):
        with pytest.raises(ValueError):
            dm.merge(img, events)


def test_bad_streams_are_refused():
    with pytest.raises(ValueError, match="not a SIDNOEL"):
        dm.read_image(b"x" * 300)
    with pytest.raises(ValueError, match="no \\$FF"):
        dm.parse_stream(bytes([0, 1]))
    with pytest.raises(ValueError, match="bad token"):
        dm.parse_stream(bytes([0xFC]))
    with pytest.raises(ValueError, match="inside a write"):
        dm.parse_stream(bytes([3]))
    with pytest.raises(ValueError, match="inside a sampler"):
        dm.parse_stream(bytes([0xFD, 1]))
    img, _ = image()
    broken = bytearray(img)
    broken[9:12] = (59).to_bytes(3, "little")
    with pytest.raises(ValueError, match="holds 60 frames"):
        dm.merge(bytes(broken), {})


def test_cli_merges_a_digi_json(tmp_path):
    img, frames = image()
    (tmp_path / "in.reu").write_bytes(img)
    (tmp_path / "digi.json").write_text(json.dumps({"frames": len(frames), "events": EVENTS}))
    assert dm.main([str(tmp_path / "in.reu"), str(tmp_path / "digi.json"), "-o", str(tmp_path / "out.reu")]) == 0
    assert (tmp_path / "out.reu").read_bytes() == dm.merge(img, EVENTS)
    (tmp_path / "digi.json").write_text(json.dumps({"frames": 5, "events": {}}))
    with pytest.raises(SystemExit):
        dm.main([str(tmp_path / "in.reu"), str(tmp_path / "digi.json")])


# --- seek records --------------------------------------------------------------------------------------------------

def silent_events():
    # voice 1 sounds from frame 3 and stops (control 0, volume 0) at frame 10
    return {"3": [[33, 40], [32, 1]], "10": [[32, 0], [33, 0]]}


def test_seek_table_walks_over_sampler_records():
    img, frames = image(200)
    merged = dm.merge(img, silent_events())
    stream, nframes, base = st.read_image(merged)
    plain, _, _ = st.read_image(img)
    starts = [0, 20, 100]
    a, _ = st.build(merged, starts=starts, total=nframes)
    b, _ = st.build(img, starts=starts, total=nframes)
    # the register snapshots are the same; only the page/offset of the stream position moves
    for k in range(3):
        assert a[k * 256:k * 256 + 253] == b[k * 256:k * 256 + 253]
    end, played = st.replay(merged, a[256:512])
    assert played == nframes - 20 and end == st.replay(img, b[256:512])[0]
    assert plain != stream


def test_a_song_start_with_a_sounding_sampler_voice_is_refused():
    img, _ = image(200)
    merged = dm.merge(img, silent_events())
    with pytest.raises(ValueError, match=r"across a song start or the wrap \(frame: voices\): 5: \[1\]"):
        st.build(merged, starts=[0, 5], total=200)
    # a voice that only has its volume left on is also loud; so is one still enabled at the wrap
    only_volume = dm.merge(img, {"3": [[33, 9]], "10": [[32, 0]]})
    with pytest.raises(ValueError, match="sound across"):
        st.build(only_volume, starts=[0, 50], total=200)
    never_stopped = dm.merge(img, {"3": [[32, 1], [33, 9]]})
    with pytest.raises(ValueError, match="200: \\[1\\]"):
        st.build(never_stopped, starts=[0, 50], total=200)
    assert st.sampler_sounding(dm.read_image(merged)[2], [5, 10, 11, 200]) == {5: [1], 10: [1], 11: [], 200: []}
