"""capture/crt_render.py: the parts that run without OBS (matching, scanline check, configuration, websocket)."""

import base64
import hashlib
import json
import shutil
import socket
import struct
import subprocess
import threading
from pathlib import Path

import crt_render as cr
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_picture_frame_retries_an_empty_read_and_then_names_time_and_stderr(monkeypatch):
    calls = []

    def fake_run(cmd, capture_output=True):
        calls.append(cmd)
        ok = len(calls) == 2                               # the fast seek returns nothing, the accurate seek works
        return subprocess.CompletedProcess(cmd, 0, b"\x07" * 6 if ok else b"", b"")
    monkeypatch.setattr(cr.subprocess, "run", fake_run)
    img = cr.picture_frame("rec.mkv", (0, 0, 3, 2), 100)
    assert img.shape == (2, 3) and len(calls) == 2 and "-ss" in calls[1][calls[1].index("-i") + 2:]

    monkeypatch.setattr(cr.subprocess, "run",
                        lambda cmd, capture_output=True: subprocess.CompletedProcess(cmd, 0, b"", b"boom"))
    with pytest.raises(RuntimeError, match=r"frame 100 \(t = 1\.99\d+ s\).*0 bytes, boom"):
        cr.picture_frame("rec.mkv", (0, 0, 3, 2), 100)


def test_main_reuses_a_recording_without_rendering(tmp_path, monkeypatch):
    monkeypatch.setattr(cr, "obs_version", lambda obs="obs": "33.0.2")
    monkeypatch.setattr(cr, "latest_obs", lambda series: "33.0.2")
    out = tmp_path / "out"
    out.mkdir()
    rec = out / "recording.mkv"

    def fake_render(source, out_dir, width, height, settings, encoder, headless, cache, seconds, obs="obs"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-c:v", "ffv1", str(rec)], check=True)
        info = dict(obs="33.0.2", c64stream="1.2.1", stats={}, filter=dict(settings))
        (out_dir / cr.INFO_FILE).write_text(json.dumps(info))
        return rec, info
    monkeypatch.setattr(cr, "render", fake_render)
    args = ["--smoke", str(out), "--frames", "20", "--lead", "5", "--width", str(cr.W), "--height", str(cr.H)]
    assert cr.main(args) == 0
    first = json.loads((out / "crt.json").read_text())
    (out / "crt.json").unlink()
    monkeypatch.setattr(cr, "render", lambda *a, **k: pytest.fail("rendered again"))
    assert cr.main([*args, "--reuse-recording", str(rec)]) == 0
    assert json.loads((out / "crt.json").read_text())["match"] == first["match"]
    with pytest.raises(SystemExit):
        cr.main([*args, "--reuse-recording", str(out / "missing.mkv")])


# ---------------------------------------------------------------- frame matching

def sigs(n, seed=0):
    rng = np.random.default_rng(seed)
    # neighbouring frames are similar, as in the fire animation: a random walk
    walk = np.cumsum(rng.normal(size=(n, cr.SIG_H, cr.SIG_W)) * 0.15, axis=0) + rng.normal(size=(1, cr.SIG_H, cr.SIG_W))
    return np.asarray([cr.normalise(s) for s in walk], np.float32)


def recorded(src, lead_in=17, tail=9):
    """A recording: still frames of source frame 0 before playback, then the source, then the last frame held."""
    return np.concatenate([np.repeat(src[:1], lead_in, axis=0), src, np.repeat(src[-1:], tail, axis=0)])


def test_match_finds_every_frame_in_order():
    src = sigs(300)
    m = cr.match(recorded(src), src, 100, 120)
    assert m["first"] == 17 + 100 and m["problems"] == [] and m["matched"] == 120 and m["margin"] > 0


@pytest.mark.parametrize("edit", ["drop", "repeat"])
def test_match_reports_a_dropped_or_repeated_frame(edit):
    src = sigs(300)
    rec = recorded(src)
    k = 17 + 100 + 50
    rec = np.delete(rec, k, axis=0) if edit == "drop" else np.insert(rec, k, rec[k], axis=0)
    m = cr.match(rec, src, 100, 120)
    if edit == "drop":
        assert m["problems"] and m["problems"][0]["position"] in (50, 51) and m["matched"] == 50
    else:                                                 # a repeated recorded frame is skipped and listed
        assert m["problems"] == [] and m["matched"] == 120 and m["duplicates"] == [k + 1]
        assert m["offset_runs"] == [[0, 117], [51, 118]]
        assert [cr.recorded_index(m, j) for j in (0, 50, 51, 119)] == [117, 167, 169, 237]
        assert all(np.allclose(rec[cr.recorded_index(m, j)], src[100 + j], atol=1e-6) for j in range(120))


def test_match_lists_a_source_frame_replaced_by_a_repeat_of_the_previous_one():
    src = sigs(300)
    rec = recorded(src)
    k = 17 + 100 + 50
    rec[k] = rec[k - 1]                                   # source frame 150 never appears; frame 149 shows twice
    m = cr.match(rec, src, 100, 120)
    assert m["problems"] == [] and m["matched"] == 120 and m["duplicates"] == []
    assert m["substituted"] == [dict(source=150, recorded=k)] and m["offset_runs"] == [[0, 117]]


def test_order_accepts_repeats_and_skips_but_not_going_back():
    src = sigs(300)
    rec = recorded(src)
    first = 17 + 100
    slow = np.concatenate([rec[:first + 30], rec[first + 29:first + 30], rec[first + 30:first + 60],
                           rec[first + 62:]])                 # one repeat, then two frames skipped
    o = cr.order(slow, src, 100, 120, first)
    assert o == dict(in_order=True, reached_end=True, repeats=1, skipped=2, backwards=0)
    back = np.concatenate([rec[:first + 40], rec[first + 35:first + 36], rec[first + 40:]])
    assert cr.order(back, src, 100, 120, first)["backwards"] == 1
    assert not cr.order(rec[:first + 50], src, 100, 120, first)["reached_end"]


def test_match_reports_a_short_recording():
    src = sigs(200)
    m = cr.match(src[:150], src, 100, 80)
    assert m["matched"] == 0 and "early" in m["problems"][0]


def test_match_ignores_a_better_scoring_lookalike_where_the_cycle_cannot_fit():
    """The opening of a cycle is nearly static: one frame can score higher at a recorded position that leaves
    no room for the cycle (1.0.2 final run) than at the true one."""
    src = sigs(200)
    rec = recorded(src)                                   # source frame 100 is at recorded 117
    rec = np.concatenate([rec, np.repeat(src[100:101], 40, axis=0)])
    rec[117] = src[100] * 0.999 + src[101] * 0.001
    m = cr.match(rec, src, 100, 80)
    assert m["first"] == 117 and m["problems"] == []


def test_signature_is_normalised_and_ignores_brightness_scale():
    rng = np.random.default_rng(3)
    rgb = rng.integers(0, 200, (cr.H, cr.W, 3)).astype(np.uint8)
    a, b = cr.signature(rgb), cr.signature((rgb * 0.7).astype(np.uint8))
    assert a.shape == (cr.SIG_H, cr.SIG_W) and abs(float(a.mean())) < 1e-5 and abs(float(a.std()) - 1) < 1e-4
    assert float((a * b).mean()) > 0.99
    assert not cr.normalise(np.zeros((4, 4))).any()


# ---------------------------------------------------------------- scanline evidence

def test_line_peak_separates_scanlines_from_a_plain_upscale():
    rng = np.random.default_rng(5)
    pic = rng.integers(0, 255, (cr.H, 64)).astype(float)
    plain = np.repeat(pic, 3, axis=0)                     # 768 rows, no gaps
    crt = plain.copy()
    crt[2::3] *= 0.4                                      # every third row dark: Classic CRT at 768 rows
    assert cr.line_peak(crt) > 10 > cr.line_peak(plain)
    assert cr.line_peak(np.ones((200, 8))) == 0.0          # too few rows


def test_scanline_rows_follow_the_readme_modes():
    assert cr.scanline_rows(0.25) == (5, 4) and cr.scanline_rows(0.5) == (3, 2)
    assert cr.scanline_rows(1.0) == (4, 2) and cr.scanline_rows(2.0) == (3, 1)


def test_scanline_gaps_accepts_one_contiguous_gap_per_line_only():
    rng = np.random.default_rng(7)
    pic = np.repeat(rng.integers(60, 250, (cr.H, 128)).astype(float), 6, axis=0)   # Normal x2: 6 rows per line
    good = pic.copy()
    good[4::6] *= 0.4
    good[5::6] *= 0.4
    assert cr.scanline_gaps(good, 6, 4) == (2 * cr.H, 0)
    split = pic.copy()                                    # two separate one-row gaps in each line
    split[2::6] *= 0.4
    split[5::6] *= 0.4
    assert cr.scanline_gaps(split, 6, 4)[1] == 2 * cr.H
    blurred = good.copy()
    blurred[3::6] = blurred[4::6]                         # the gap bleeds into a bright row
    assert cr.scanline_gaps(blurred, 6, 4)[1] == 2 * cr.H
    assert cr.scanline_gaps(np.zeros((60, 128)), 6, 4) == (0, 0)                  # black: nothing to judge


# ---------------------------------------------------------------- layout and configuration

def test_picture_box_uses_integer_vertical_multiples_of_the_filter_size():
    normal, wide = dict(scan_line_distance=0.5), dict(scan_line_distance=1.0)
    assert cr.virtual_size(normal) == (1152, 768) and cr.virtual_size(wide) == (1536, 1024)
    assert cr.virtual_size(dict(scan_line_distance=0.25)) == (1920, 1280)
    assert cr.virtual_size(dict(scan_line_distance=2.0)) == (1152, 768) and cr.virtual_size({}) == (384, 256)
    # README table, 1920x1080 canvas: Normal 1092x816 for the 272-line stream; here 256 lines
    assert cr.picture_box(1152, 768, normal) == (30, 0, 1092, 768)
    assert cr.picture_box(3840, 2160, normal) == (828, 312, 2184, 1536)          # x2: 4 bright + 2 dark rows
    assert cr.picture_box(3840, 2160, wide) == (464, 56, 2912, 2048)             # x2: 4 bright + 4 dark rows
    assert cr.picture_box(3840, 2160, {}) == (464, 56, 2912, 2048)               # x8, no scanlines
    for box in (cr.picture_box(3840, 2160, normal), cr.picture_box(3840, 2160, wide)):
        assert box[1] % 2 == 0 and box[3] % 2 == 0                               # 4:2:0 chroma rows stay aligned
    with pytest.raises(SystemExit):
        cr.picture_box(1000, 700, normal)


def test_scene_puts_the_filter_on_a_group_around_the_media_source(tmp_path):
    s = cr.scene_collection(tmp_path / "source.mkv", 3840, 2160, dict(crt_preset="Classic CRT"))
    scene, media = s["sources"]
    (group,) = s["groups"]
    assert media["id"] == "ffmpeg_source" and media["filters"] == []
    assert media["settings"]["local_file"] == str(tmp_path / "source.mkv") and not media["settings"]["looping"]
    assert group["filters"][0]["id"] == "c64_stream_effects"
    assert group["filters"][0]["settings"] == dict(crt_preset="Classic CRT")
    assert (group["settings"]["cx"], group["settings"]["cy"]) == (cr.W, cr.H)
    assert group["settings"]["items"][0]["source_uuid"] == media["uuid"]
    item = scene["settings"]["items"][0]
    assert item["source_uuid"] == group["uuid"] and item["bounds_type"] == 0 and item["scale_filter"] == "point"
    assert item["pos"] == dict(x=464.0, y=56.0) and item["scale"] == dict(x=2912 / 384, y=8.0)


def test_write_config_writes_an_isolated_profile(tmp_path):
    cfg = tmp_path / "config"
    cr.write_config(cfg, tmp_path / "rec", tmp_path / "src.mkv", 3840, 2160, "nvenc", dict(crt_preset="X"))
    obs = cfg / "obs-studio"
    basic = (obs / "basic/profiles" / cr.PROFILE / "basic.ini").read_text()
    for line in ("FPSNum=985248", "FPSDen=19656", "BaseCX=3840", "OutputCY=2160", "RecEncoder=obs_nvenc_hevc_tex",
                 f"RecFilePath={tmp_path / 'rec'}", "RecFormat2=mkv"):
        assert line in basic
    assert json.loads((obs / "basic/profiles" / cr.PROFILE / "recordEncoder.json").read_text())["rate_control"] == "CQP"
    ws = json.loads((obs / "plugin_config/obs-websocket/config.json").read_text())
    assert ws["server_port"] == cr.WS_PORT and not ws["auth_required"]
    assert f"ServerPort={cr.WS_PORT}" in (obs / "user.ini").read_text()
    scenes = json.loads((obs / "basic/scenes" / f"{cr.COLLECTION}.json").read_text())
    assert scenes["groups"][0]["filters"][0]["settings"] == dict(crt_preset="X")


def test_obs_filter_settings_keep_overrides_from_being_replaced_by_the_preset(tmp_path):
    ini = tmp_path / "effect_presets.ini"
    ini.write_text("[Classic CRT]\nscan_line_distance=0.5\nscan_line_strength=0.6\n")
    plain = cr.obs_filter_settings(dict(crt_preset="Classic CRT"), ini)
    assert plain == dict(crt_preset="Classic CRT", scan_line_distance=0.5, scan_line_strength=0.6, preserve_size=False)
    wide = cr.obs_filter_settings(dict(crt_preset="Classic CRT", scan_line_distance=1.0), ini)
    assert wide == dict(crt_preset="", scan_line_distance=1.0, scan_line_strength=0.6, preserve_size=False)
    assert cr.obs_filter_settings(dict(crt_preset="", bloom_strength=0.3), ini)["crt_preset"] == ""


def test_preset_values(tmp_path):
    ini = tmp_path / "effect_presets.ini"
    ini.write_text("# comment\n[Classic CRT]\nscan_line_distance=0.5\nafterglow_duration_ms=0\nPixel=1.0\n")
    assert cr.preset_values("Classic CRT", ini) == dict(scan_line_distance=0.5, afterglow_duration_ms=0, Pixel=1.0)
    assert cr.preset_values("Classic CRT", tmp_path / "missing.ini") == {}
    with pytest.raises(SystemExit):
        cr.preset_values("Nope", ini)


# ---------------------------------------------------------------- tool lookups

def test_latest_obs_and_c64stream(monkeypatch):
    def fake(url):
        if "launchpad" in url:
            return dict(entries=[dict(source_package_version="33.0.2-0obsproject1~resolute",
                                      distro_series_link="https://api.launchpad.net/1.0/ubuntu/resolute"),
                                 dict(source_package_version="32.2.0-0obsproject1~noble",
                                      distro_series_link="https://api.launchpad.net/1.0/ubuntu/noble")])
        return dict(tag_name="1.2.1", assets=[dict(name="c64stream-1.2.1-windows-x64.zip", browser_download_url="w"),
                                              dict(name="c64stream-1.2.1-x86_64-linux-gnu.deb",
                                                   browser_download_url="https://example.invalid/c.deb")])
    monkeypatch.setattr(cr, "http_json", fake)
    assert cr.latest_obs("noble") == "32.2.0" and cr.latest_obs("resolute") == "33.0.2"
    assert cr.latest_obs("plucky") is None and cr.latest_obs(None) is None
    assert cr.latest_c64stream() == ("1.2.1", "https://example.invalid/c.deb")
    monkeypatch.setattr(cr, "http_json", lambda url: dict(tag_name="9", assets=[]))
    with pytest.raises(RuntimeError):
        cr.latest_c64stream()


@pytest.mark.skipif(shutil.which("dpkg-deb") is None, reason="needs dpkg-deb")
def test_install_c64stream_from_a_deb(tmp_path):
    pkg = tmp_path / "pkg"
    (pkg / "DEBIAN").mkdir(parents=True)
    (pkg / "DEBIAN/control").write_text("Package: c64stream\nVersion: 0.0.1\nArchitecture: amd64\n"
                                        "Maintainer: test <t@example.invalid>\nDescription: test\n")
    (pkg / "usr/lib/x86_64-linux-gnu/obs-plugins").mkdir(parents=True)
    (pkg / "usr/lib/x86_64-linux-gnu/obs-plugins/c64stream.so").write_bytes(b"\x7fELF")
    (pkg / "usr/share/obs/obs-plugins/c64stream").mkdir(parents=True)
    (pkg / "usr/share/obs/obs-plugins/c64stream/effect_presets.ini").write_text("[Default]\n")
    deb = tmp_path / "c.deb"
    subprocess.run(["dpkg-deb", "--build", "--root-owner-group", str(pkg), str(deb)], check=True, capture_output=True)
    cache, config = tmp_path / "cache", tmp_path / "config"
    assert cr.install_c64stream(cache, config, "0.0.1", deb.as_uri()) == "0.0.1"
    plugin = config / "obs-studio/plugins/c64stream"
    assert (plugin / "bin/64bit/c64stream.so").read_bytes() == b"\x7fELF"
    assert (plugin / "data/effect_presets.ini").exists()
    deb.unlink()                                          # the second install comes from the cache
    cr.install_c64stream(cache, config, "0.0.1", deb.as_uri())
    assert (plugin / "bin/64bit/c64stream.so").exists()


# ---------------------------------------------------------------- obs-websocket client

class FakeObs(threading.Thread):
    """Just enough of obs-websocket 5: handshake, Hello/Identify, a ping, and requests (the first answer 207)."""

    def __init__(self):
        super().__init__(daemon=True)
        self.server = socket.socket()
        self.server.bind(("127.0.0.1", 0))
        self.server.listen(1)
        self.port = self.server.getsockname()[1]
        self.requests = []

    def frame(self, conn, data, op=1):
        n = len(data)
        head = bytes([0x80 | op]) + (bytes([n]) if n < 126 else bytes([126]) + struct.pack(">H", n))
        conn.sendall(head + data)

    def read(self, f):
        b0, b1 = f.read(2)
        n = b1 & 0x7F
        if n == 126:
            n = struct.unpack(">H", f.read(2))[0]
        elif n == 127:
            n = struct.unpack(">Q", f.read(8))[0]
        mask = f.read(4)
        data = bytes(c ^ mask[i % 4] for i, c in enumerate(f.read(n)))
        return b0 & 0x0F, data

    def run(self):
        conn, _ = self.server.accept()
        f = conn.makefile("rb")
        key = ""
        while (line := f.readline().decode().strip()):
            if line.lower().startswith("sec-websocket-key:"):
                key = line.split(":", 1)[1].strip()
        accept = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest())
        conn.sendall(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                     b"Sec-WebSocket-Accept: " + accept + b"\r\n\r\n")
        self.frame(conn, json.dumps(dict(op=0, d=dict(rpcVersion=1))).encode())
        assert json.loads(self.read(f)[1])["op"] == 1
        self.frame(conn, json.dumps(dict(op=2, d=dict(negotiatedRpcVersion=1))).encode())
        self.frame(conn, b"ping", op=9)
        first = True
        while True:
            try:
                op, data = self.read(f)
            except (ValueError, OSError):
                return
            if op == 0xA:
                continue
            req = json.loads(data)["d"]
            self.requests.append(req["requestType"])
            if first:
                status = dict(result=False, code=207)
                first = False
            elif req["requestType"] == "Fail":
                status = dict(result=False, code=600, comment="no")
            else:
                status = dict(result=True, code=100)
            self.frame(conn, json.dumps(dict(op=5, d=dict(eventType="X"))).encode())    # an event to skip
            body = dict(requestType=req["requestType"], requestId=req["requestId"], requestStatus=status,
                        responseData=dict(echo=req.get("requestData"), pad="x" * 300))
            self.frame(conn, json.dumps(dict(op=7, d=body)).encode())


def test_obs_socket_handshake_requests_and_retries():
    fake = FakeObs()
    fake.start()
    ws = cr.ObsSocket(fake.port, timeout=10)
    assert ws.call("GetVersion", ready_timeout=5, a=1)["echo"] == dict(a=1)   # first answer 207, then retried
    assert ws.call("GetStats")["pad"] == "x" * 300
    with pytest.raises(RuntimeError):
        ws.call("Fail")
    ws.close()
    assert fake.requests == ["GetVersion", "GetVersion", "GetStats", "Fail"]


def test_obs_socket_gives_up_without_a_server():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    with pytest.raises(RuntimeError):
        cr.ObsSocket(port, timeout=0.5)


# ---------------------------------------------------------------- source round trip

@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
def test_source_and_recording_signatures_agree(tmp_path):
    frames = list(cr.smoke_frames(6))
    assert all(f.shape == (cr.H, cr.W, 3) and f.dtype == np.uint8 for f in frames)
    src = cr.write_source(iter(frames), 6, tmp_path / "s.mkv")
    back = cr.recording_signatures(tmp_path / "s.mkv", (0, 0, cr.W, cr.H))
    assert back.shape == src.shape
    m = cr.match(back, src, 1, 4)
    assert m["problems"] == [] and m["first"] == 1


# ---------------------------------------------------------------- main with OBS replaced

@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
@pytest.mark.parametrize("scanlines", [False, True])
def test_main_matches_and_checks_scanlines(tmp_path, monkeypatch, scanlines):
    """main() end to end with render() replaced by the source itself (no CRT effect in it)."""
    monkeypatch.setattr(cr, "obs_version", lambda obs="obs": "33.0.2")
    monkeypatch.setattr(cr, "latest_obs", lambda series: "33.0.2")
    filt = dict(scan_line_distance=0.5, scan_line_strength=0.6) if scanlines else {}

    width, height = (1152, 768) if scanlines else (cr.W, cr.H)

    def fake_render(source, out_dir, width, height, settings, encoder, headless, cache, seconds, obs="obs"):
        assert settings["crt_preset"] == "Classic CRT"
        full = dict(settings, **filt)
        x, y, w, h = cr.picture_box(width, height, full)
        rec = out_dir / "recording.mkv"                   # the source placed like OBS would, without effects
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-vf",
                        f"scale={w}:{h}:flags=neighbor,pad={width}:{height}:{x}:{y}", "-c:v", "ffv1", str(rec)],
                       check=True)
        return rec, dict(obs="33.0.2", c64stream="1.2.1", stats={}, filter=full)
    monkeypatch.setattr(cr, "render", fake_render)
    out = tmp_path / "out"
    code = cr.main(["--smoke", str(out), "--frames", "20", "--lead", "5", "--width", str(width),
                    "--height", str(height)])
    result = json.loads((out / "crt.json").read_text())
    assert result["match"]["problems"] == [] and result["recording_first"] == 5 and result["source_first"] == 5
    assert result["scanline_peak"] < 10
    assert code == (1 if scanlines else 0)                 # a plain picture has no scanlines


def test_main_refuses_an_old_obs_when_asked(tmp_path, monkeypatch):
    monkeypatch.setattr(cr, "obs_version", lambda obs="obs": "32.0.0")
    monkeypatch.setattr(cr, "latest_obs", lambda series: "33.0.2")
    with pytest.raises(SystemExit):
        cr.main(["--smoke", str(tmp_path), "--require-latest-obs"])


def test_stop_obs_ends_the_whole_process_group(tmp_path):
    # a shell that ignores SIGTERM in a child: the group is gone only after SIGKILL
    p = cr.start_obs(["sh", "-c", "sleep 30 & trap '' TERM; sleep 30; wait"], {}, tmp_path / "log")
    cr.stop_obs(p, timeout=0.5)
    with pytest.raises(ProcessLookupError):
        import os
        os.killpg(p.pid, 0)
    cr.stop_obs(p)                                         # already gone: no error


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
def test_main_puts_the_intro_head_before_the_cycle_and_checks_it(tmp_path, monkeypatch):
    monkeypatch.setattr(cr, "obs_version", lambda obs="obs": "33.0.2")
    monkeypatch.setattr(cr, "latest_obs", lambda series: "33.0.2")

    def fake_render(source, out_dir, width, height, settings, encoder, headless, cache, seconds, obs="obs"):
        x, y, w, h = cr.picture_box(width, height, settings)
        rec = out_dir / "recording.mkv"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source), "-vf",
                        f"scale={w}:{h}:flags=neighbor,pad={width}:{height}:{x}:{y}", "-c:v", "ffv1", str(rec)],
                       check=True)
        return rec, dict(obs="33.0.2", c64stream="1.2.1", stats={}, filter=settings)
    monkeypatch.setattr(cr, "render", fake_render)
    out = tmp_path / "out"
    code = cr.main(["--smoke", str(out), "--frames", "120", "--lead", "5", "--width", str(cr.W),
                    "--height", str(cr.H), "--intro"])
    result = json.loads((out / "crt.json").read_text())
    assert code == 0
    assert result["intro_frames"] == 120 and result["intro_first"] == 5 and result["recording_first"] == 125
    assert result["intro_check"] == dict(checked=120, problems=[])
    assert result["match"]["problems"] == [] and result["match"]["matched"] == 120


class RecordingObs:
    """Answers StartRecord only after `ignore` requests, as OBS on the CI runner sometimes does."""

    def __init__(self, ignore):
        self.ignore, self.active, self.calls = ignore, False, []

    def call(self, name, **_):
        self.calls.append(name)
        if name == "StartRecord":
            self.active = self.ignore <= 0
            self.ignore -= 1
        return dict(outputActive=self.active)


def test_start_recording_repeats_the_request_and_reports_failure(monkeypatch):
    monkeypatch.setattr(cr.time, "sleep", lambda s: None)
    clock = iter(range(0, 10 ** 6, 5))
    monkeypatch.setattr(cr.time, "monotonic", lambda: next(clock))
    obs = RecordingObs(ignore=1)
    assert cr.start_recording(obs, seconds=10)
    assert obs.calls.count("StartRecord") == 2
    obs = RecordingObs(ignore=5)
    assert not cr.start_recording(obs, attempts=3, seconds=10)
    assert obs.calls.count("StartRecord") == 3
