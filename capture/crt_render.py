#!/usr/bin/env python3
"""Render a CRT look onto a verified capture with C64 Stream's effects in OBS, and prove it frame by frame.

The CRT look (scanlines, blur, bloom, afterglow) comes from the C64 Stream Effects filter of the
c64stream OBS plugin (https://github.com/chrisgleissner/c64stream), not from code in this
repository. This script drives OBS; it does not reimplement the effects.

Steps:
  1. Tools. The latest c64stream release (.deb, Linux x86_64) is downloaded into a cache and
     installed as a user plugin of a separate OBS configuration (XDG_CONFIG_HOME under the work
     directory), so the user's own OBS settings, scenes and plugins are never read or changed.
     OBS itself is the system OBS (tools/install_obs.sh installs the latest from the OBS PPA); its
     version is compared with the PPA's latest for this Ubuntu series and recorded.
  2. Source. The pixel-exact 384x256 picture of capture frames [start - lead, start + frames + lead)
     is written losslessly (FFV1) at the PAL rate. The lead frames give the filter and the media
     source time to settle; frames before the cycle start are the end of the previous cycle in a
     continuous recording, so the afterglow at the cycle start matches the loop.
  3. Render. OBS plays the source through a Media Source with the C64 Stream Effects filter on a
     WIDTHxHEIGHT canvas at 985248/19656 fps and records it (NVENC HEVC near-lossless on a local
     GPU, x264 in CI). obs-websocket (built into OBS) starts the recording, restarts playback,
     waits for the end and stops the recording.
  4. Proof. OBS plays in real time and could repeat or skip a frame under load. Every recorded
     frame is matched against the source frames through a coarse signature that ignores the
     effects (area downscale to 48x32 luma, normalised): the recording must contain the source
     frames start .. start + frames - 1 consecutively, each frame being the best match of its
     position, with no repeat and no gap. crt.json records the first recorded frame of the cycle,
     which capture/release_export.py --video takes.

Usage:
  .venv/bin/python capture/crt_render.py CAPTURE OUT_DIR --start-frame N --frames N
      [--preset "Classic CRT"] [--set key=value ...] [--width 3840 --height 2160] [--headless]
  .venv/bin/python capture/crt_render.py --smoke OUT_DIR [--headless]     # synthetic input, CI
"""

import argparse
import base64
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[1]
PAL_CLOCK, FRAME_CYCLES = 985248, 19656
FPS = f"{PAL_CLOCK}/{FRAME_CYCLES}"
W, H = 384, 256
SIG_W, SIG_H = 48, 32
REPO = "chrisgleissner/c64stream"
PPA = "https://api.launchpad.net/1.0/~obsproject/+archive/ubuntu/obs-studio"
PROFILE = COLLECTION = "SidNoelCRT"
SOURCE = "C64 Picture"
GROUP = "C64 CRT"
FILTER = "C64 Stream Effects"
WS_PORT = 4466


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- tools

def http_json(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "sid-noel-crt-render"})
    token = os.environ.get("GITHUB_TOKEN") if "api.github.com" in url else None
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def latest_c64stream():
    """(tag, url of the Linux x86_64 .deb) of the latest c64stream release."""
    rel = http_json(f"https://api.github.com/repos/{REPO}/releases/latest")
    for a in rel["assets"]:
        if a["name"].endswith("-x86_64-linux-gnu.deb"):
            return rel["tag_name"], a["browser_download_url"]
    raise RuntimeError(f"no Linux .deb in c64stream release {rel['tag_name']}")


def install_c64stream(cache, config, tag=None, url=None):
    """Download (cached) and install the plugin into config/obs-studio/plugins/c64stream."""
    if tag is None:
        tag, url = latest_c64stream()
    tree = cache / f"c64stream-{tag}"
    if not (tree / "usr").exists():
        cache.mkdir(parents=True, exist_ok=True)
        deb = cache / f"c64stream-{tag}.deb"
        log(f"downloading c64stream {tag}")
        urllib.request.urlretrieve(url, deb)
        tmp = Path(tempfile.mkdtemp(dir=cache))
        subprocess.run(["dpkg-deb", "-x", str(deb), str(tmp)], check=True)
        tmp.rename(tree)
    so = next((tree / "usr/lib").rglob("obs-plugins/c64stream.so"))
    data = tree / "usr/share/obs/obs-plugins/c64stream"
    dest = config / "obs-studio/plugins/c64stream"
    shutil.rmtree(dest, ignore_errors=True)
    (dest / "bin/64bit").mkdir(parents=True)
    shutil.copy2(so, dest / "bin/64bit/c64stream.so")
    shutil.copytree(data, dest / "data")
    return tag


def ubuntu_series():
    try:
        return subprocess.run(["lsb_release", "-cs"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def latest_obs(series):
    """Latest obs-studio version in the OBS PPA for an Ubuntu series, or None."""
    if not series:
        return None
    data = http_json(f"{PPA}?ws.op=getPublishedSources&source_name=obs-studio&status=Published")
    for e in data.get("entries", []):
        if e["distro_series_link"].rstrip("/").endswith("/" + series):
            return e["source_package_version"].split("-")[0]
    return None


def obs_version(obs="obs"):
    out = subprocess.run([obs, "--version"], capture_output=True, text=True, check=True).stdout
    return out.strip().split()[-1].split("-")[0]


# ---------------------------------------------------------------- OBS configuration

GLOBAL_INI = """[General]
EnableCrashReporting=false
EnableUpdater=false
FirstRun=false
AutoConfigCompleted=true
SafeMode=false
DisableSafeMode=true
EnableAutoConfig=false
WarnBeforeStoppingRecord=false
ShowWhatsNew=false
Pre19Defaults=false
Pre21Defaults=false
Pre23Defaults=false
Pre24.1Defaults=false

[Basic]
Profile={profile}
ProfileDir={profile}
SceneCollection={collection}
SceneCollectionFile={collection}
ConfigOnNewProfile=false

[BasicWindow]
SysTrayEnabled=true
SysTrayWhenStarted=true

[OBSWebSocket]
FirstLoad=false
ServerEnabled=true
ServerPort={port}
AlertsEnabled=false
AuthRequired=false
"""

PROFILE_INI = """[General]
Name={profile}

[Output]
Mode=Advanced

[AdvOut]
RecType=Standard
RecFilePath={out}
RecFormat2=mkv
RecEncoder={encoder}
RecUseRescale=false
RecTracks=1
FFOutputToFile=true

[Video]
BaseCX={width}
BaseCY={height}
OutputCX={width}
OutputCY={height}
FPSType=2
FPSNum={num}
FPSDen={den}
ScaleType=lanczos
ColorFormat=NV12
ColorSpace=709
ColorRange=Partial

[Audio]
SampleRate=48000
ChannelSetup=Stereo
"""

ENCODERS = {
    # name: (OBS encoder id, recordEncoder.json)
    "nvenc": ("obs_nvenc_hevc_tex", dict(rate_control="CQP", cqp=14, preset2="p5", tune="hq", bf=0)),
    "x264": ("obs_x264", dict(rate_control="CRF", crf=14, preset="ultrafast", keyint_sec=2)),
}


# Pixel-perfect scanlines (c64stream README, "Perfect Scan Lines"): the filter draws the picture at an
# internal size that is an integer multiple of the C64 picture (2 bright + 1 dark rows per C64 line for
# Normal, so x3), and the scene item must show that size at an integer vertical multiple with point
# (nearest-neighbour) scaling. Width does not affect horizontal scanlines; it is set explicitly to the
# C64's PAL pixel aspect as in the README's table (1456 px wide for 1536 px of square pixels).
PIXEL_ASPECT = 1456 / 1536


def scanline_rows(scan_line_distance):
    """(rows per C64 line, bright rows) inside the filter, per scanline mode; the remaining rows of the
    line are its gap. The README modes: Tight 4+1, Normal 2+1, Wide 2+2, Extra Wide 1+2."""
    f = pattern_factor(scan_line_distance)
    d = float(scan_line_distance)
    bright = {5: 4, 4: 2}.get(f, 1 if d > 1.0 else 2)
    return f, bright


def pattern_factor(scan_line_distance):
    """Internal scale of a scanline mode (c64stream src/video/c64-effect-geometry.c)."""
    d = float(scan_line_distance)
    if d <= 0:
        return 1
    if d <= 0.25:
        return 5                                  # Tight: 4 bright + 1 dark
    if d <= 0.5:
        return 3                                  # Normal: 2 bright + 1 dark
    if d <= 1.0:
        return 4                                  # Wide: 2 bright + 2 dark
    return 3                                      # Extra Wide: 1 bright + 2 dark


def virtual_size(settings):
    """The filter's output size for a W x H source (preserve_size off), as c64_effect_scale_dimension."""
    f = pattern_factor(settings.get("scan_line_distance", 0))
    return (int(W * float(settings.get("pixel_width", 1.0)) * f),
            int(H * float(settings.get("pixel_height", 1.0)) * f))


def picture_box(width, height, settings, aspect=PIXEL_ASPECT):
    """Placement of the filtered picture: the largest integer vertical multiple of the filter's size that
    fits the canvas, the width at the PAL pixel aspect, centred. Returns (x, y, w, h)."""
    vw, vh = virtual_size(settings)
    k = min(height // vh, int(width // (vw * aspect)))
    if k < 1:
        raise SystemExit(f"a {width}x{height} canvas is smaller than the filter's {vw}x{vh} picture")
    h = vh * k
    w = int(round(vw * k * aspect / 2)) * 2
    return (width - w) // 2, (height - h) // 2, w, h


def scene_item(name, uuid, item_id, pos, align, scale=(1.0, 1.0)):
    """A scene item at pos with the given alignment and scale, drawn with point (nearest) scaling."""
    return dict(name=name, source_uuid=uuid, visible=True, locked=False, rot=0.0, align=align,
                bounds_type=0, bounds_align=0, bounds_crop=False,
                pos=dict(x=float(pos[0]), y=float(pos[1])), scale=dict(x=float(scale[0]), y=float(scale[1])),
                bounds=dict(x=0.0, y=0.0), crop_left=0, crop_top=0, crop_right=0, crop_bottom=0, id=item_id,
                group_item_backup=False, scale_filter="point", blend_method="default", blend_type="normal",
                private_settings={})


def scene_collection(source_path, width, height, filter_settings):
    """Scene > group (with the C64 Stream Effects filter) > Media Source.

    The filter sits on a group around the Media Source, not on the Media Source itself: c64stream
    1.2.1 renders a target without OBS_SOURCE_CUSTOM_DRAW through obs_source_default_render, which
    calls the target's video_render, and an asynchronous source such as ffmpeg_source has none (a
    NULL call, OBS crashes). A group draws through obs_source_video_render and has the size of its
    content (384x256), so the filter sees the C64 picture at its own size.
    """
    ids = dict(scene="5a6b7c8d-0000-4000-8000-000000000001", media="5a6b7c8d-0000-4000-8000-000000000002",
               group="5a6b7c8d-0000-4000-8000-000000000004", filter="5a6b7c8d-0000-4000-8000-000000000003")
    x, y, w, h = picture_box(width, height, filter_settings)
    vw, vh = virtual_size(filter_settings)
    top_left = 5                                  # OBS_ALIGN_LEFT | OBS_ALIGN_TOP
    group = dict(name=GROUP, uuid=ids["group"], id="group", versioned_id="group",
                 settings=dict(id_counter=1, custom_size=True, cx=W, cy=H,
                               items=[scene_item(SOURCE, ids["media"], 1, (0, 0), top_left)]),
                 filters=[dict(name=FILTER, uuid=ids["filter"], id="c64_stream_effects",
                               versioned_id="c64_stream_effects", settings=filter_settings, enabled=True)],
                 enabled=True, muted=False, mixers=0, private_settings={})
    scene = dict(name="Scene", uuid=ids["scene"], id="scene", versioned_id="scene",
                 settings=dict(id_counter=1, custom_size=False,
                               items=[scene_item(GROUP, ids["group"], 1, (x, y), top_left,
                                                 scale=(w / vw, h / vh))]),
                 enabled=True, muted=False, mixers=0, filters=[], private_settings={})
    media = dict(name=SOURCE, uuid=ids["media"], id="ffmpeg_source", versioned_id="ffmpeg_source",
                 settings=dict(is_local_file=True, local_file=str(source_path), looping=False,
                               restart_on_activate=False, clear_on_media_end=False, close_when_inactive=False,
                               hw_decode=False),
                 filters=[], enabled=True, muted=True, mixers=0, private_settings={})
    return dict(name=COLLECTION, current_scene="Scene", current_program_scene="Scene",
                scene_order=[dict(name="Scene")], sources=[scene, media], groups=[group], transitions=[],
                quick_transitions=[], current_transition="Cut", transition_duration=0, modules={})


def obs_filter_settings(settings, presets_ini):
    """The filter's settings: the preset's values with the overrides on top, all written explicitly.

    c64stream re-applies a named preset when the filter is created or updated, which would undo any
    override, so with overrides the preset name is left empty (the values still say exactly what is
    drawn). Preserve size is off: pixel-perfect scanlines need the filter's own size on the canvas.
    """
    preset = settings.get("crt_preset") or ""
    base = preset_values(preset, presets_ini) if preset else {}
    overrides = {k: v for k, v in settings.items() if k != "crt_preset"}
    full = {**base, **overrides, "preserve_size": False}
    full["crt_preset"] = preset if all(base.get(k) == v for k, v in overrides.items()) else ""
    return full


def preset_values(preset, presets_ini=None):
    """Values of a preset from the plugin's effect_presets.ini (written explicitly into the filter)."""
    if presets_ini is None or not presets_ini.exists():
        return {}
    import configparser
    cp = configparser.ConfigParser()
    cp.optionxform = str
    cp.read(presets_ini)
    if preset not in cp:
        raise SystemExit(f"unknown c64stream preset {preset!r}; have {', '.join(cp.sections())}")
    out = {}
    for k, v in cp[preset].items():
        out[k] = int(v) if v.lstrip("-").isdigit() else float(v)
    return out


def write_config(config, out_dir, source_path, width, height, encoder, settings):
    obs_dir = config / "obs-studio"
    (obs_dir / "basic/profiles" / PROFILE).mkdir(parents=True, exist_ok=True)
    (obs_dir / "basic/scenes").mkdir(parents=True, exist_ok=True)
    (obs_dir / "global.ini").write_text(GLOBAL_INI.format(profile=PROFILE, collection=COLLECTION, port=WS_PORT))
    (obs_dir / "user.ini").write_text(GLOBAL_INI.format(profile=PROFILE, collection=COLLECTION, port=WS_PORT))
    enc_id, enc_settings = ENCODERS[encoder]
    prof = obs_dir / "basic/profiles" / PROFILE
    (prof / "basic.ini").write_text(PROFILE_INI.format(profile=PROFILE, out=out_dir, encoder=enc_id, width=width,
                                                       height=height, num=PAL_CLOCK, den=FRAME_CYCLES))
    (prof / "recordEncoder.json").write_text(json.dumps(enc_settings))
    ws = obs_dir / "plugin_config/obs-websocket"
    ws.mkdir(parents=True, exist_ok=True)
    (ws / "config.json").write_text(json.dumps(dict(alerts_enabled=False, auth_required=False, first_load=False,
                                                    server_enabled=True, server_port=WS_PORT,
                                                    server_password="")))
    (obs_dir / "basic/scenes" / f"{COLLECTION}.json").write_text(
        json.dumps(scene_collection(source_path, width, height, settings), indent=2))


# ---------------------------------------------------------------- obs-websocket (v5, no authentication)

class ObsSocket:
    """Minimal obs-websocket 5 client over a plain socket (RFC 6455 text frames)."""

    def __init__(self, port, timeout=90.0):
        """Connect, retrying the connection and the handshake until OBS accepts it or timeout s pass."""
        deadline = time.monotonic() + timeout
        while True:
            try:
                self._connect(port)
                return
            except (OSError, RuntimeError) as error:
                self.close()
                if time.monotonic() > deadline:
                    raise RuntimeError(f"no obs-websocket connection on port {port}: {error}") from None
                time.sleep(1.0)

    def _connect(self, port):
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=5)
        self.sock.settimeout(30)
        key = base64.b64encode(os.urandom(16)).decode()
        self.sock.sendall((f"GET / HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\n"
                           f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n"
                           "Sec-WebSocket-Protocol: obswebsocket.json\r\n\r\n").encode())
        head = b""
        while b"\r\n\r\n" not in head:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("obs-websocket closed during the handshake")
            head += chunk
        if b" 101 " not in head.split(b"\r\n", 1)[0]:
            raise RuntimeError(f"obs-websocket handshake failed: {head[:200]!r}")
        self.buf = head.split(b"\r\n\r\n", 1)[1]
        hello = self.recv()
        if hello.get("op") != 0:
            raise RuntimeError(f"expected Hello, got {hello}")
        self.send(dict(op=1, d=dict(rpcVersion=1, eventSubscriptions=0)))
        if self.recv().get("op") != 2:
            raise RuntimeError("obs-websocket did not identify the client")
        self.n = 0

    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise RuntimeError("obs-websocket closed")
            self.buf += chunk
        data, self.buf = self.buf[:n], self.buf[n:]
        return data

    def recv(self):
        payload = b""
        while True:
            b0, b1 = self._read(2)
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._read(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._read(8))[0]
            mask = self._read(4) if b1 & 0x80 else None
            data = self._read(n)
            if mask:
                data = bytes(c ^ mask[i % 4] for i, c in enumerate(data))
            op = b0 & 0x0F
            if op == 8:
                raise RuntimeError("obs-websocket closed the connection")
            if op == 9:                                   # ping
                self._frame(0xA, data)
                continue
            payload += data
            if b0 & 0x80 and op in (0, 1):
                return json.loads(payload)

    def _frame(self, op, data):
        mask = os.urandom(4)
        n = len(data)
        head = bytes([0x80 | op])
        if n < 126:
            head += bytes([0x80 | n])
        elif n < 65536:
            head += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            head += bytes([0x80 | 127]) + struct.pack(">Q", n)
        self.sock.sendall(head + mask + bytes(c ^ mask[i % 4] for i, c in enumerate(data)))

    def send(self, msg):
        self._frame(1, json.dumps(msg).encode())

    def call(self, request, ready_timeout=120.0, **data):
        """One request; while OBS is still starting (status 207) it is repeated for up to ready_timeout s."""
        deadline = time.monotonic() + ready_timeout
        while True:
            self.n += 1
            rid = str(self.n)
            self.send(dict(op=6, d=dict(requestType=request, requestId=rid, requestData=data)))
            while True:
                m = self.recv()
                if m.get("op") == 7 and m["d"].get("requestId") == rid:
                    break
            st = m["d"]["requestStatus"]
            if st.get("result"):
                return m["d"].get("responseData") or {}
            if st.get("code") == 207 and time.monotonic() < deadline:
                time.sleep(1.0)
                continue
            raise RuntimeError(f"{request} failed: {st}")

    def close(self):
        try:
            self.sock.close()
        except (OSError, AttributeError):
            pass


# ---------------------------------------------------------------- source and signatures

def write_source(frames, count, out, keep=None):
    """Write `count` RGB frames from the iterator losslessly (FFV1) at the PAL rate. Returns the signatures,
    and with keep=(lo, hi) also the full-resolution luma of source frames lo..hi-1."""
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", FPS, "-i", "-", "-c:v", "ffv1", "-level", "3", "-pix_fmt", "bgr0", "-g", "1", str(out)]
    sig = np.empty((count, SIG_H, SIG_W), np.float32)
    kept = []
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE) if out else None      # out=None: signatures only
    try:
        for i, rgb in enumerate(frames):
            if i >= count:
                break
            if p:
                p.stdin.write(np.ascontiguousarray(rgb, np.uint8).tobytes())
            sig[i] = signature(rgb)
            if keep and keep[0] <= i < keep[1]:
                kept.append(head_luma(rgb))
    finally:
        if p:
            p.stdin.close()
    if p and p.wait():
        raise RuntimeError("ffmpeg failed writing the source")
    return (sig, kept) if keep else sig


def signature(rgb):
    """Coarse luma signature that the CRT effects do not change much: area mean over 8x8 blocks."""
    y = rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722
    hh, ww = y.shape
    s = y.reshape(SIG_H, hh // SIG_H, SIG_W, ww // SIG_W).mean(axis=(1, 3))
    return normalise(s)


def normalise(s):
    s = s.astype(np.float32) - s.mean()
    sd = s.std()
    return s / sd if sd > 0 else s


def head_luma(rgb):
    """Full-resolution luma of a source frame, for the intro head check, with the BT.601 weights that
    ffmpeg's rgb-to-gray conversion applies to the recording (head_check), so saturated colours agree."""
    return np.round(rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114).astype(np.uint8)


def head_alignment(rec, src, win=25, tol=1e-3):
    """Window starts where the recorded head fits a one-frame shift of the source better than the source.

    rec and src are lists of prepared frames (zero mean, unit deviation, or zero). A dropped or repeated
    frame shifts every later frame by one, so every window after it scores higher against the shifted
    source; ties between frames that look alike (the held title) do not."""
    n = len(rec)
    score = {d: np.array([float((src[k + d] * rec[k]).mean()) if 0 <= k + d < len(src) else -9.0
                          for k in range(n)]) for d in (-1, 0, 1)}
    cum = {d: np.concatenate([[0.0], np.cumsum(v)]) for d, v in score.items()}
    bad = []
    for a in range(1, n - win):
        s = {d: cum[d][a + win] - cum[d][a] for d in score}
        if max(s[-1], s[1]) > s[0] + tol * win:
            bad.append(a)
    return bad


def head_check(path, box, rec_first, luma):
    """The intro head (black, a slowly fading title and dim snow) is too uniform for the 48x32 signatures and
    the per-frame match. The recorded head frames rec_first.. are reduced to the 384x256 C64 grid and, after
    a light blur that absorbs the CRT filter's blur and scanlines, aligned window by window against the
    source head (head_alignment). Returns dict(checked, problems=[window starts])."""
    from scipy.ndimage import gaussian_filter
    x, y, w, h = box
    n = len(luma)
    cmd = ["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf",
           f"select='between(n,{rec_first},{rec_first + n - 1})',crop={w}:{h}:{x}:{y},"
           f"scale={W}:{H}:flags=area,format=gray", "-fps_mode", "passthrough", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout

    def prep(a):
        a = gaussian_filter(a.astype(np.float32), 1.0)
        a -= a.mean()
        sd = a.std()
        return a / sd if sd > 1e-3 else a * 0
    rec = [prep(f) for f in np.frombuffer(raw, np.uint8).reshape(-1, H, W)]
    if len(rec) < n:
        return dict(checked=len(rec), problems=["recording ends in the intro head"])
    return dict(checked=n, problems=head_alignment(rec, [prep(f) for f in luma]))


def recording_signatures(path, box):
    """Signatures of every frame of a recording, from the picture box, decoded by ffmpeg."""
    x, y, w, h = box
    cmd = ["ffmpeg", "-loglevel", "error", "-hwaccel", "auto", "-i", str(path), "-vf",
           f"crop={w}:{h}:{x}:{y},scale={SIG_W}:{SIG_H}:flags=area,format=gray", "-fps_mode", "passthrough",
           "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = SIG_W * SIG_H
    sigs = []
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        sigs.append(normalise(np.frombuffer(b, np.uint8).reshape(SIG_H, SIG_W)))
    if p.wait():
        raise RuntimeError("ffmpeg failed decoding the recording")
    return np.asarray(sigs, np.float32)


def match(rec, src, first_src, count, window=3):
    """Locate source frames first_src .. first_src+count-1 in the recording.

    Returns dict(first=recorded index of source frame first_src, problems=[...], margin=min score
    margin). Each recorded frame first+k must match source frame first_src+k better than any other
    source frame within +-window, by a positive margin.
    """
    flat_src = src.reshape(len(src), -1)
    flat_rec = rec.reshape(len(rec), -1)
    d = flat_src.shape[1]
    # anchor: the recorded index where source frames first_src.. start. Only anchors that leave room for all
    # `count` frames can be right, and the score sums a run of 60 consecutive frames: the opening of a cycle is
    # nearly static, so one frame scores almost the same at many recorded positions (1.0.2 final run: a single
    # frame scored higher at recorded 52222 than at the true 762, which put the checks past the end).
    run = max(1, min(60, len(src) - first_src, len(rec)))
    top = len(rec) - run
    per_frame = flat_rec @ flat_src[first_src:first_src + run].T / d
    scores = np.zeros(top + 1)
    for k in range(run):
        scores += per_frame[k:top + 1 + k, k]
    scores /= run
    room = max(0, len(rec) - count)                    # anchors that leave room for all the frames
    anchor = int(np.argmax(scores[:room + 1]))
    best = int(np.argmax(scores))
    if best > room and scores[best] - scores[anchor] > 1e-3:
        anchor = best                                  # clearly a truncated recording, reported below
    problems = []
    margins = []
    if anchor < 0 or anchor + count > len(rec):
        return dict(first=anchor, problems=[f"recording ends {anchor + count - len(rec)} frames early"],
                    margin=None, matched=0, duplicates=[], substituted=[], offset_runs=[])
    # Walk the recording in order. Each recorded frame is the next source frame (it is mapped), the source
    # frame before it (a duplicate, listed and skipped), or anything else (a problem: a missing or out of
    # order frame). `frame_map[k]` is the recorded index of source frame first_src + k.
    frame_map = [anchor]
    dups = []
    substituted = []
    cur = first_src
    for r in range(anchor + 1, len(rec)):
        if len(frame_map) >= count or len(problems) > 50:
            break
        lo, hi = max(0, cur - window), min(len(src), cur + window + 1)
        cand = flat_src[lo:hi] @ flat_rec[r] / d
        best = lo + int(np.argmax(cand))
        if best == cur:
            dups.append(r)
        elif best == cur + 2 and dups and dups[-1] == r - 1:
            # The recorded frame before this one repeats the previous source frame in the slot of source frame
            # cur + 1, which never appears (a frame replaced by a repeat): it stands for that frame.
            dups.pop()
            substituted.append(dict(source=cur + 1, recorded=r - 1))
            frame_map.append(r - 1)
            frame_map.append(r)
            cur += 2
        elif best == cur + 1:
            others = np.delete(cand, best - lo)
            margins.append(float(cand[best - lo] - (others.max() if len(others) else -1.0)))
            frame_map.append(r)
            cur += 1
        else:
            problems.append(dict(position=len(frame_map), recorded=r, expected=cur + 1, best=best))
    if len(frame_map) < count and not problems:
        problems.append(f"recording ends {count - len(frame_map)} frames early")
    runs = []
    for k, r in enumerate(frame_map):
        if not runs or runs[-1][1] != r - k:
            runs.append([k, r - k])
    return dict(first=anchor, problems=problems, margin=min(margins) if margins else None,
                median_margin=float(np.median(margins)) if margins else None, matched=len(frame_map),
                duplicates=dups, substituted=substituted, offset_runs=runs)


def recorded_index(match_result, k):
    """Recorded index of cycle frame k: the offset of the last run that starts at or before k."""
    off = match_result["first"]
    for start, offset in match_result.get("offset_runs") or [[0, off]]:
        if start > k:
            break
        off = offset
    return k + off


def order(rec, src, first_src, count, anchor, ahead=4):
    """The weaker proof for a renderer that may fall behind real time (software OpenGL in CI): from the
    anchor on, every recorded frame is a source frame, never an earlier one than its predecessor and at
    most `ahead` frames later, until the last source frame first_src+count-1 is reached. Repeats and
    skips are counted. Returns dict(in_order, reached_end, repeats, skipped, backwards)."""
    flat_src = src.reshape(len(src), -1)
    flat_rec = rec.reshape(len(rec), -1)
    d = flat_src.shape[1]
    last = first_src + count - 1
    j = first_src
    repeats = skipped = backwards = 0
    for r in range(anchor + 1, len(rec)):
        lo, hi = max(0, j - 2), min(len(src), j + ahead + 1)
        b = lo + int(np.argmax(flat_src[lo:hi] @ flat_rec[r] / d))
        if b < j:
            backwards += 1
            continue
        repeats += b == j
        skipped += max(0, b - j - 1)
        j = b
        if j >= last:
            break
    return dict(in_order=backwards == 0, reached_end=j >= last, repeats=repeats, skipped=skipped,
                backwards=backwards)


def scanline_peak(recording, box, frame):
    """Scanline evidence in one recorded frame: the spectral peak of the row-mean luma profile at one
    cycle per C64 line (256 over the picture height), relative to the median of its neighbourhood.
    About 90 for c64stream's Classic CRT at 768 to 2160 lines; below 1 for a plain upscale."""
    return line_peak(picture_frame(recording, box, frame))


def line_peak(img):
    prof = img.mean(axis=1)
    prof = prof - np.convolve(prof, np.ones(15) / 15, mode="same")
    spec = np.abs(np.fft.rfft(prof * np.hanning(len(prof))))
    k = H                                         # cycles over the picture height: one per C64 line
    if len(spec) < k + 41:
        return 0.0                                # too few rows to resolve a line period
    noise = np.median(np.r_[spec[k - 40:k - 5], spec[k + 6:k + 41]])
    return float(spec[k - 2:k + 3].max() / noise) if noise > 0 else 0.0


def scanline_gaps(img, rows_per_line, bright_rows, block=64, floor=40):
    """Check that every C64 line shows one scanline: its bright rows first, then one contiguous gap
    of the remaining rows, every gap row darker than every bright row. Checked per block of `block`
    columns where the line is not near black. Returns (lines checked, lines that fail)."""
    h, w = img.shape
    checked = failed = 0
    for x0 in range(0, w - block + 1, block):
        rows = img[:, x0:x0 + block].mean(axis=1)[:h - h % rows_per_line].reshape(-1, rows_per_line)
        lit = rows.max(axis=1) > floor
        ok = rows[:, :bright_rows].min(axis=1) > rows[:, bright_rows:].max(axis=1)
        checked += int(lit.sum())
        failed += int((lit & ~ok).sum())
    return checked, failed


def picture_frame(recording, box, frame):
    """The luma of the picture box of recorded frame `frame`. A fast seek to t can return no frame (measured
    on the 2758 s 4K HEVC recording of the 1.0.2 CRT run), so the read is retried with seeks that decode from an
    earlier point and a slightly later time before it fails with the time and ffmpeg's messages."""
    x, y, w, h = box
    t = frame * FRAME_CYCLES / PAL_CLOCK
    notes = []
    for back, delta in ((0.0, 0.0), (2.0, 0.0), (5.0, 0.01), (10.0, -0.01)):
        start = max(0.0, t + delta - back)
        cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.4f}", "-i", str(recording)]
        if back and start < t + delta:
            cmd += ["-ss", f"{t + delta - start:.4f}"]            # accurate seek: decode from `start` up to t
        cmd += ["-frames:v", "1", "-vf", f"crop={w}:{h}:{x}:{y},format=gray", "-f", "rawvideo", "-"]
        run = subprocess.run(cmd, capture_output=True)
        if run.returncode == 0 and len(run.stdout) == w * h:
            return np.frombuffer(run.stdout, np.uint8).reshape(h, w).astype(np.float64)
        notes.append(f"{' '.join(cmd[3:7])}: exit {run.returncode}, {len(run.stdout)} bytes, "
                     f"{run.stderr.decode(errors='replace').strip()}")
    raise RuntimeError(f"no picture of frame {frame} (t = {t:.4f} s) in {recording} (expected {w * h} bytes): "
                       + "; ".join(notes))


# ---------------------------------------------------------------- render

INFO_FILE = "render-info.json"     # what render() ran with, for --reuse-recording


def render(source, out_dir, width, height, settings, encoder, headless, cache, seconds, obs="obs"):  # pragma: no cover
    """Run OBS on the source and return the recording path and what ran.

    Needs OBS and a display (or Xvfb), so the unit tests do not run it; the crt-smoke CI job does.
    """
    work = out_dir / "obs"
    shutil.rmtree(work, ignore_errors=True)
    config = work / "config"
    rec_dir = work / "recordings"
    rec_dir.mkdir(parents=True)
    tag = install_c64stream(cache, config)
    presets = config / "obs-studio/plugins/c64stream/data/effect_presets.ini"
    full = obs_filter_settings(settings, presets)
    write_config(config, rec_dir.resolve(), source.resolve(), width, height, encoder, full)
    env = dict(os.environ, XDG_CONFIG_HOME=str(config))
    cmd = [obs, "--multi", "--disable-updater", "--disable-missing-files-check", "--disable-shutdown-check",
           "--minimize-to-tray", "--profile", PROFILE, "--collection", COLLECTION]
    if headless:
        cmd = ["xvfb-run", "-a", "-s", "-screen 0 1920x1080x24", *cmd]
        env["LIBGL_ALWAYS_SOFTWARE"] = "1"
    elif nvidia_offload():
        # Render on the NVIDIA GPU even when the desktop runs on an integrated GPU (PRIME offload).
        env.update(__NV_PRIME_RENDER_OFFLOAD="1", __GLX_VENDOR_LIBRARY_NAME="nvidia",
                   __EGL_VENDOR_LIBRARY_FILENAMES=NVIDIA_EGL)
    # A fresh OBS configuration accepts StartRecord without recording until OBS has been started
    # once (measured with OBS 33.0.2), so OBS is started once and closed before the real run.
    p = start_obs(cmd, env, work / "obs-first-start.log")
    try:
        ObsSocket(WS_PORT, timeout=120).call("GetVersion")
    finally:
        stop_obs(p)
    p = start_obs(cmd, env, work / "obs.log")
    ws = None
    try:
        ws = ObsSocket(WS_PORT, timeout=120)
        ver = ws.call("GetVersion")
        log(f"OBS {ver.get('obsVersion')}, obs-websocket {ver.get('obsWebSocketVersion')}, c64stream {tag}")
        filters = ws.call("GetSourceFilterList", sourceName=GROUP).get("filters", [])
        if not any(f.get("filterKind") == "c64_stream_effects" and f.get("filterEnabled") for f in filters):
            raise RuntimeError(f"the C64 Stream Effects filter is not active: {filters}")
        ws.call("TriggerMediaInputAction", inputName=SOURCE,
                mediaAction="OBS_WEBSOCKET_MEDIA_INPUT_ACTION_STOP")
        time.sleep(1.0)
        if not start_recording(ws):
            # OBS on the CI runner sometimes queues StartRecord to its user-interface thread and never runs it
            # (its log then shows nothing until shutdown). OBS is restarted with --startrecording, which starts
            # the recording during start-up, with the picture source emptied so that nothing of the clip is
            # recorded before the restart below.
            log("StartRecord was ignored; restarting OBS with --startrecording")
            ws.call("SetInputSettings", inputName=SOURCE, inputSettings={"local_file": ""})
            ws.close()
            ws = None
            stop_obs(p)
            p = start_obs([*cmd, "--startrecording"], env, work / "obs-startrecording.log")
            ws = ObsSocket(WS_PORT, timeout=120)
            if not wait_recording(ws, 30):
                raise RuntimeError("the recording did not start")
            ws.call("SetInputSettings", inputName=SOURCE, inputSettings={"local_file": str(source.resolve())})
            time.sleep(1.0)
            ws.call("TriggerMediaInputAction", inputName=SOURCE,
                    mediaAction="OBS_WEBSOCKET_MEDIA_INPUT_ACTION_STOP")
        time.sleep(1.0)
        ws.call("TriggerMediaInputAction", inputName=SOURCE,
                mediaAction="OBS_WEBSOCKET_MEDIA_INPUT_ACTION_RESTART")
        t0 = time.monotonic()
        state = None
        while True:
            time.sleep(1.0)
            st = ws.call("GetMediaInputStatus", inputName=SOURCE)
            state = st.get("mediaState")
            if state == "OBS_MEDIA_STATE_ENDED":
                break
            if time.monotonic() - t0 > seconds * 1.5 + 60:
                raise RuntimeError(f"playback did not end (state {state})")
        time.sleep(1.0)
        stats = ws.call("GetStats")
        out = ws.call("StopRecord").get("outputPath")
        deadline = time.monotonic() + 120
        while ws.call("GetRecordStatus").get("outputActive"):         # the muxer finishes the file
            if time.monotonic() > deadline:
                raise RuntimeError("the recording did not stop")
            time.sleep(0.5)
        wait_file_stable(Path(out))
        log(f"recorded {out}; OBS render skipped {stats.get('renderSkippedFrames')} of "
            f"{stats.get('renderTotalFrames')}, output skipped {stats.get('outputSkippedFrames')}")
        info = dict(obs=ver.get("obsVersion"), c64stream=tag, stats=stats, filter=full)
        (out_dir / INFO_FILE).write_text(json.dumps(dict(info, recording=str(out)), indent=2) + "\n")
        return Path(out), info
    finally:
        if ws:
            ws.close()
        stop_obs(p)


def wait_recording(ws, seconds):
    deadline = time.monotonic() + seconds
    while not ws.call("GetRecordStatus").get("outputActive"):
        if time.monotonic() > deadline:
            return False
        time.sleep(0.5)
    return True


def start_recording(ws, attempts=3, seconds=15):
    """StartRecord, repeated: OBS sometimes ignores the first request after a fresh configuration."""
    for attempt in range(attempts):
        ws.call("StartRecord")
        if wait_recording(ws, seconds):
            return True
        log(f"the recording did not start (attempt {attempt + 1})")
    return False


def start_obs(cmd, env, log_path):
    with open(log_path, "w") as logf:
        return subprocess.Popen(cmd, env=env, stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)


def stop_obs(p, timeout=60):
    """SIGTERM to OBS's process group (OBS saves its configuration and exits); wait until every
    process of the group is gone (under xvfb-run, OBS can outlive the xvfb-run process); SIGKILL
    after timeout s."""
    try:
        os.killpg(p.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    deadline = time.monotonic() + timeout
    while True:
        p.poll()
        try:
            os.killpg(p.pid, 0)
        except ProcessLookupError:
            return
        if time.monotonic() > deadline:
            os.killpg(p.pid, signal.SIGKILL)
            deadline = time.monotonic() + 10
        time.sleep(0.2)


NVIDIA_EGL = "/usr/share/glvnd/egl_vendor.d/10_nvidia.json"


def nvidia_offload():
    return Path(NVIDIA_EGL).exists() and shutil.which("nvidia-smi") is not None


def wait_file_stable(path, timeout=120):
    deadline = time.monotonic() + timeout
    last = -1
    while time.monotonic() < deadline:
        size = path.stat().st_size if path.exists() else -1
        if size > 0 and size == last:
            return
        last = size
        time.sleep(1.0)
    raise RuntimeError(f"{path} is not complete")


# ---------------------------------------------------------------- smoke input

def smoke_frames(count):
    """Distinct, scene-like frames for the CI smoke test: the uPic still with the fire animation."""
    meta = json.loads((ROOT / "art/out/upic/scene.json").read_text())
    still = np.load(ROOT / "art/out/upic/scene.indices.npy")
    fire = np.load(ROOT / "art/out/upic/fire.indices.npy", mmap_mode="r")
    pal = np.asarray(meta["palette"], np.uint8).reshape(-1, 3)
    bx0, fy0, bx1, fy1 = meta["firebox"]
    mask = np.zeros_like(still, bool)
    for col, y, n in meta["fire_columns"]:
        mask[y:y + n, 2 * col:2 * col + 2] = True
    fmask = mask[fy0:fy1, bx0:bx1]
    for i in range(count):
        idx = still.copy()
        region = idx[fy0:fy1, bx0:bx1]
        region[fmask] = np.asarray(fire[i % len(fire)])[fmask]
        yield pal[idx]


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("capture", type=Path, nargs="?", help="capture directory (frames/, palettes.npy)")
    ap.add_argument("out", type=Path, help="output directory")
    ap.add_argument("--start-frame", type=int, default=0)
    ap.add_argument("--frames", type=int)
    ap.add_argument("--lead", type=int, default=100, help="extra frames before and after (default 100)")
    ap.add_argument("--preset", default="Classic CRT", help="c64stream effect preset (default Classic CRT)")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                    help="override one filter setting, e.g. afterglow_duration_ms=30")
    ap.add_argument("--width", type=int, default=3840)
    ap.add_argument("--height", type=int, default=2160)
    ap.add_argument("--encoder", choices=sorted(ENCODERS), help="recording encoder (default nvenc if available)")
    ap.add_argument("--headless", action="store_true", help="run OBS under Xvfb (software OpenGL; CI)")
    ap.add_argument("--cache", type=Path, default=ROOT / "build/crt-cache")
    ap.add_argument("--obs", default="obs", help="OBS binary")
    ap.add_argument("--require-latest-obs", action="store_true", help="fail if OBS is older than the PPA's latest")
    ap.add_argument("--max-problems", type=int, default=0, help="frame mismatches allowed (default 0)")
    ap.add_argument("--max-duplicates", type=int, default=0,
                    help="recorded frames that repeat the previous source frame (skipped, listed) allowed (default 0)")
    ap.add_argument("--max-substituted", type=int, default=0,
                    help="source frames that show the previous frame again in the recording (listed) allowed "
                         "(default 0)")
    ap.add_argument("--realtime-tolerant", action="store_true",
                    help="CI with software OpenGL: accept repeated or skipped frames if the recording shows the "
                         "source frames in order to the last one (the exact frame match is still reported)")
    ap.add_argument("--min-scanline-peak", type=float, default=10.0,
                    help="required scanline evidence when the filter draws scanlines (default 10)")
    ap.add_argument("--max-gap-failures", type=int, default=0,
                    help="C64 line samples allowed without one contiguous scanline gap (default 0)")
    ap.add_argument("--reuse-recording", type=Path, metavar="MKV",
                    help="skip the OBS render: use this recording of OUT/source.mkv (OBS version, filter settings and "
                         "stats from OUT/render-info.json) and run the checks; the source signatures are recomputed "
                         "from the capture")
    ap.add_argument("--smoke", action="store_true", help="synthetic scene input of --frames (default 150)")
    ap.add_argument("--intro", action="store_true",
                    help="put the intro head (capture/intro.py over the first frames) before the cycle in the source")
    args = ap.parse_args(argv)

    overrides = {}
    for kv in args.set:
        k, _, v = kv.partition("=")
        overrides[k] = int(v) if v.lstrip("-").isdigit() else float(v)
    settings = dict(crt_preset=args.preset, **overrides)
    encoder = args.encoder or ("nvenc" if shutil.which("nvidia-smi") and not args.headless else "x264")

    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    series = ubuntu_series()
    have = obs_version(args.obs)
    try:
        latest = latest_obs(series)
    except OSError as e:                           # offline: only --require-latest-obs needs the answer
        latest = None
        log(f"cannot look up the latest OBS ({e})")
        if args.require_latest_obs:
            raise SystemExit("the latest OBS version is unknown") from e
    log(f"OBS {have} (latest in the OBS PPA for {series}: {latest})")
    if latest and have != latest and args.require_latest_obs:
        raise SystemExit(f"OBS {have} is not the latest ({latest}); run tools/install_obs.sh")

    lead = args.lead
    head = 0
    if args.smoke:
        nframes = args.frames or 150
        frames = smoke_frames(nframes + 2 * lead)
        first_src = lead
        if args.intro:
            import intro
            head = min(intro.INTRO_FRAMES, nframes)
            sm = list(frames)
            frames = iter(sm[:lead] + [intro.intro_frame(f, k) for k, f in enumerate(sm[lead:lead + head])]
                          + sm[lead:])
    else:
        if args.capture is None or args.frames is None:
            ap.error("CAPTURE and --frames are required without --smoke")
        from release_export import Capture, stream_rgb
        cap = Capture(args.capture)
        nframes = args.frames
        s0 = max(0, args.start_frame - lead)
        s1 = min(cap.n, args.start_frame + nframes + lead)
        first_src = args.start_frame - s0
        frames = stream_rgb(cap, s0, s1 - s0)
        if args.intro:
            import itertools
            import intro
            head = intro.INTRO_FRAMES
            frames = itertools.chain(
                stream_rgb(cap, s0, first_src),
                (intro.intro_frame(f, k) for k, f in enumerate(stream_rgb(cap, args.start_frame, head))),
                stream_rgb(cap, args.start_frame, s1 - args.start_frame))
        lead = None
    total = (nframes + 2 * args.lead if args.smoke else s1 - s0) + head
    source = out / "source.mkv"
    reuse = args.reuse_recording
    if reuse and not (source.exists() and reuse.exists() and (out / INFO_FILE).exists()):
        raise SystemExit(f"--reuse-recording needs {source}, {reuse} and {out / INFO_FILE}")
    log(f"{'computing the signatures of' if reuse else 'writing'} the {total}-frame lossless source")
    out_file = None if reuse else source
    if head:
        src_sig, luma = write_source(frames, total, out_file, keep=(first_src, first_src + head))
    else:
        src_sig = write_source(frames, total, out_file)
    seconds = total * FRAME_CYCLES / PAL_CLOCK
    if reuse:
        rec, info = reuse, json.loads((out / INFO_FILE).read_text())
        log(f"reusing the recording {rec} (OBS {info['obs']}, c64stream {info['c64stream']})")
    else:
        rec, info = render(source, out, args.width, args.height, settings, encoder, args.headless, args.cache,
                           seconds, obs=args.obs)
    wait_file_stable(rec)
    box = picture_box(args.width, args.height, info["filter"])
    log("matching recorded frames against the source")
    rec_sig = recording_signatures(rec, box)
    m = match(rec_sig, src_sig, first_src + head, nframes)
    first = m["first"]                            # recorded index of cycle frame 0 (after the intro head)
    result = dict(recording=str(rec.resolve()), source=str(source.resolve()), frames=nframes,
                  source_first=first_src + head, recording_first=first, recorded_frames=len(rec_sig),
                  intro_frames=head, intro_first=first - head,
                  picture_box=box, width=args.width, height=args.height, encoder=encoder,
                  obs_version=info["obs"], obs_latest_ppa=latest, c64stream=info["c64stream"],
                  filter=info["filter"], obs_stats=info["stats"], match=m,
                  capture=str(args.capture) if args.capture else None, start_frame=args.start_frame)
    if m.get("margin") is None and m["matched"] == 0:       # no alignment: the frame checks below have no place to look
        (out / "crt.json").write_text(json.dumps(result, indent=2) + "\n")
        log(f"the recording does not hold the cycle: {m['problems']}")
        return 1
    filt = info["filter"]
    draws_scanlines = float(filt.get("scan_line_distance", 0)) > 0 and float(filt.get("scan_line_strength", 0)) > 0
    result["scanline_peak"] = scanline_peak(rec, box, recorded_index(m, nframes // 2))
    if draws_scanlines:
        f, bright = scanline_rows(filt["scan_line_distance"])
        per_line = box[3] // H
        k = per_line // f
        checked = failed = 0
        for frac in (0.1, 0.5, 0.9):
            c, bad = scanline_gaps(picture_frame(rec, box, recorded_index(m, int(nframes * frac))), per_line, bright * k)
            checked, failed = checked + c, failed + bad
        result["scanline_gaps"] = dict(rows_per_line=per_line, bright_rows=bright * k, gap_rows=per_line - bright * k,
                                       lines_checked=checked, lines_failed=failed)
    (out / "crt.json").write_text(json.dumps(result, indent=2) + "\n")
    log(f"scanline peak {result['scanline_peak']:.1f}")
    if draws_scanlines:
        g = result["scanline_gaps"]
        log(f"scanlines: {g['bright_rows']} bright + {g['gap_rows']} gap rows per C64 line; "
            f"{g['lines_failed']} of {g['lines_checked']} line samples without one contiguous gap")
        if result["scanline_peak"] < args.min_scanline_peak:
            log(f"the recording shows no scanlines (peak {result['scanline_peak']:.1f} < {args.min_scanline_peak})")
            return 1
        if g["lines_failed"] > args.max_gap_failures:
            log("the scanline gaps are not exact")
            return 1
    if head:
        result["intro_check"] = head_check(rec, box, first - head, luma)
        (out / "crt.json").write_text(json.dumps(result, indent=2) + "\n")
        log(f"intro head: {len(result['intro_check']['problems'])} problems in {head} frames")
    log(f"matched {m['matched']}/{nframes} frames (minimum margin {m['margin']}, median "
        f"{m.get('median_margin')}); {len(m['problems'])} problems")
    if args.realtime_tolerant:
        o = order(rec_sig, src_sig, first_src + head, nframes, first)
        result["order"] = o
        (out / "crt.json").write_text(json.dumps(result, indent=2) + "\n")
        log(f"order: {o}")
        return 0 if o["in_order"] and o["reached_end"] else 1
    result["max_duplicates"] = args.max_duplicates
    log(f"{len(m['duplicates'])} duplicated recorded frames skipped: {m['duplicates'][:20]}")
    result["max_substituted"] = args.max_substituted
    log(f"{len(m['substituted'])} source frames replaced by a repeat of the previous frame: {m['substituted'][:20]}")
    if len(m["duplicates"]) > args.max_duplicates or len(m["substituted"]) > args.max_substituted:
        log(f"more than {args.max_duplicates} duplicated recorded frames or {args.max_substituted} substituted frames")
        (out / "crt.json").write_text(json.dumps(result, indent=2) + "\n")
        return 1
    (out / "crt.json").write_text(json.dumps(result, indent=2) + "\n")
    if len(m["problems"]) + len(result.get("intro_check", {}).get("problems", [])) > args.max_problems:
        log(json.dumps(m["problems"][:10]))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
