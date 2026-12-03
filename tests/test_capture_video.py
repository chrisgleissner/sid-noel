"""Video receiver: frames are written by a background thread and write errors are reported."""

import contextlib
import struct
import zlib

import capture_video
import pytest
from capture_video import WIDTH
from capture_video import capture_video as run_capture

DEVICE = "10.0.0.64"
HEIGHT = 272


def packets(frames, first_seq=0):
    seq = first_seq
    for number in frames:
        for line in range(0, HEIGHT, 4):
            flags = line | (0x8000 if line == HEIGHT - 4 else 0)
            header = struct.pack("<HHHHBBH", seq, number, flags, WIDTH, 4, 4, 0)
            yield header + bytes([number & 0xFF]) * 768
            seq = (seq + 1) & 0xFFFF


class FakeSocket:
    def __init__(self, data):
        self.data = iter(data)

    def settimeout(self, value):
        pass

    def recvfrom(self, size):
        try:
            return next(self.data), (DEVICE, 11000)
        except StopIteration:
            raise TimeoutError from None


def fake_stream(data):
    @contextlib.contextmanager
    def stream(host, kind, ip, port):
        yield FakeSocket(data), DEVICE
    return stream


def decode_first_byte(path):
    png = path.read_bytes()
    start = png.index(b"IDAT") + 4
    length = struct.unpack(">I", png[start - 8:start - 4])[0]
    rows = zlib.decompress(png[start:start + length])
    return rows[1]


def test_frames_written_in_order(tmp_path, monkeypatch):
    monkeypatch.setattr(capture_video, "udp_stream", fake_stream(list(packets([7, 8, 9]))))
    report = run_capture("c64u", None, 11000, tmp_path / "frames", 3, "pal", seconds=60)
    files = sorted((tmp_path / "frames").glob("*.png"))
    assert [f.name for f in files] == ["000000.png", "000001.png", "000002.png"]
    assert [decode_first_byte(f) for f in files] == [n << 4 for n in (7, 8, 9)]  # nibbles swapped
    assert report["complete"] == 3 and report["missing_frames"] == 0


def test_missing_frame_counted(tmp_path, monkeypatch):
    monkeypatch.setattr(capture_video, "udp_stream", fake_stream(list(packets([1, 3]))))
    report = run_capture("c64u", None, 11000, tmp_path / "frames", 2, "pal", seconds=60)
    assert report["complete"] == 2 and report["missing_frames"] == 1


def test_write_error_is_raised(tmp_path, monkeypatch):
    def broken(*args, **kwargs):
        raise OSError("disk full")

    monkeypatch.setattr(capture_video, "write_png", broken)
    monkeypatch.setattr(capture_video, "udp_stream", fake_stream(list(packets([1, 2]))))
    with pytest.raises(RuntimeError, match="disk full"):
        run_capture("c64u", None, 11000, tmp_path / "frames", 2, "pal", seconds=60)
