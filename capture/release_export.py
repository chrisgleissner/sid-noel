#!/usr/bin/env python3
"""Turn a verified uPic hardware capture into a YouTube-ready MP4 (host only, no hardware access).

Video: the 384x256 picture (VIC rows 9..264, colours from palettes.npy) scaled x8 with
nearest-neighbour to 3072x2048 and centred in a 3840x2160 (4K UHD) frame with black bars, so every
C64 pixel is an 8x8 block on a 4K screen. H.264 yuv420p, CRF 16, preset slow (X264_PRESET overrides it), -g 100, faststart, encoded
at the true PAL rate 985248/19656 = 50.1245 fps. Frame timestamps are exact multiples of 19656
PHI2 cycles (video track timescale 985248).

Audio: audio.wav is a C64U stream at about 47,983 Hz. It is relabelled with asetrate (nearest
integer rate), converted to 48 kHz by aresample (sample-rate conversion only, no speed change)
and encoded as AAC 320 kbit/s. asetrate takes an integer, so the residual rate error
(|R - round(R)| / R, 2.4 ppm for u4b = 6 ms in 45 minutes) is centred on the middle of the clip
and written to the sidecar.

A/V placement:
  1. The capture audio's log-energy envelope is cross-correlated with a host emulation of the same
     music (tools/preview.py on the music REU named in report.json) in 20 s windows over the
     start and the end of the capture. The lag is the engine time of capture-audio sample 0; the
     slope of the lag over time gives the true sample rate.
  2. Video frame i is engine frame F0 + i, where F0 is the fire replay alignment from
     upic_check.py (check.json, 0 mismatches) or start.frames of report.json. The music starts at
     engine frame 0.
  3. The audio is delayed or trimmed so that audio and video share the engine clock. The measured
     values are written to a JSON sidecar next to the MP4 (<output>.sync.json).

Residual error: video frame i is the frame in which the engine ran work frame F0 + i; the capture
video path (VIC stream) and the audio path (UDP packetiser) have fixed latencies inside the C64U
that are not visible from the host, so a constant offset of that size can remain. It is not
estimated here (--av-trim-ms applies a hand-measured value).

Frames are streamed (PNG decode with a bounded look-ahead), so a capture of 810,000 files is
never held in memory.

--crt CRT.json: the picture comes from a CRT rendering of the same frames instead (capture/crt_render.py:
c64stream's C64 Stream Effects in OBS, already 3840x2160, every frame proven to be the capture frame of its
position; the few duplicated recorded frames OBS can add are skipped through the match's offset runs). The recording
is cut at the first frame of the cycle and re-encoded with the settings above; the
audio, its placement and all checks are unchanged. The thumbnail then comes from the CRT rendering too.

--repeat N: the encoded segment is concatenated N times with the ffmpeg concat demuxer and
-c copy for the video. The audio is the segment's PCM repeated at exact sample boundaries and
encoded as one AAC stream, then muxed with -c copy; separately encoded AAC segments would each
add encoder priming and leave a gap at every join.

Usage:
  .venv/bin/python capture/release_export.py capture/out/upic/u4b out/u4b.mp4 [--start-frame N]
      [--frames N] [--repeat N] [--thumbnail t.png --thumb-frame N] [--verify] [--work DIR]
"""

import argparse
import collections
import concurrent.futures as cf
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import intro  # noqa: E402

AUDIO_FADE_S = 0.5          # the first copy fades in over the decay of the cycle's closing chord

ROOT = Path(__file__).resolve().parents[1]
ROW0 = 9
W, H = 384, 256
SCALE = 8                      # integer nearest-neighbour scale of the C64 picture
OUT_W, OUT_H = 3840, 2160      # 4K UHD frame; the 3:2 picture is centred with black bars
PAL_CLOCK = 985248
FRAME_CYCLES = 19656
T = FRAME_CYCLES / PAL_CLOCK            # seconds per video / engine frame
FPS = f"{PAL_CLOCK}/{FRAME_CYCLES}"
OUT_RATE = 48000
GRID = 0.0025                           # envelope grid, s


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- capture access

class Capture:
    def __init__(self, directory):
        self.dir = Path(directory)
        self.report = json.loads((self.dir / "report.json").read_text())
        self.pals = np.load(self.dir / "palettes.npy", mmap_mode="r")
        self.frames_dir = self.dir / "frames"
        n = self.report.get("video", {}).get("complete") or len(self.pals)
        self.n = int(min(n, len(self.pals)))
        for i in (0, self.n - 1):
            if not self.path(i).exists():
                raise SystemExit(f"missing frame {self.path(i)}")
        with wave.open(str(self.dir / "audio.wav")) as w:
            self.channels, self.sampwidth = w.getnchannels(), w.getsampwidth()
            self.wav_rate, self.samples = w.getframerate(), w.getnframes()
        if self.sampwidth != 2:
            raise SystemExit("audio.wav must be 16 bit")
        self.reu = ROOT / self.report["reu"]

    def path(self, i):
        return self.frames_dir / f"{i:06d}.png"

    def engine_frame0(self, override=None):
        """Engine frame number of video frame 0, and where it came from."""
        if override is not None:
            return override, "--engine-frame0"
        chk = self.dir / "check.json"
        if chk.exists():
            a = json.loads(chk.read_text()).get("alignment", {})
            if a.get("offset") is not None and a.get("mismatches", 1) == 0:
                return int(a["offset"]), "fire replay (check.json)"
        return int(self.report["start"]["frames"]), "report.json start.frames"

    def read_audio(self, s0, s1):
        s0, s1 = max(0, int(s0)), min(self.samples, int(s1))
        with wave.open(str(self.dir / "audio.wav")) as w:
            w.setpos(s0)
            raw = w.readframes(s1 - s0)
        a = np.frombuffer(raw, "<i2").reshape(-1, self.channels).astype(np.float32) / 32768.0
        return a.mean(1)


def stream_rgb(cap, first, count, workers=6, ahead=48):
    """Yield RGB frames for capture indices first..first+count-1 with bounded look-ahead."""
    def load(i):
        idx = np.asarray(Image.open(cap.path(i)))[ROW0:ROW0 + H]
        return np.ascontiguousarray(np.asarray(cap.pals[i])[idx])
    with cf.ThreadPoolExecutor(workers) as ex:
        q = collections.deque()
        nxt, end = first, first + count
        while nxt < end and len(q) < ahead:
            q.append(ex.submit(load, nxt))
            nxt += 1
        while q:
            yield q.popleft().result()
            if nxt < end:
                q.append(ex.submit(load, nxt))
                nxt += 1


# ---------------------------------------------------------------- envelope correlation

def envelope(x, rate, t0):
    """Log energy (10 ms windows every 2.5 ms): returns (times, values)."""
    hop = max(1, int(round(rate * GRID)))
    win = 4 * hop
    n = (len(x) - win) // hop
    if n <= 0:
        return np.zeros(0), np.zeros(0)
    c = np.concatenate([[0.0], np.cumsum(x.astype(np.float64) ** 2)])
    k = np.arange(n) * hop
    e = (c[k + win] - c[k]) / win
    return t0 + (k + win / 2) / rate, np.log10(e + 1e-9)


def correlate(tc, ec, te, ee, guess, span):
    """Lag L (engine time = capture time + L) and Pearson r at the peak, searched in guess +- span."""
    from scipy.signal import fftconvolve
    if len(tc) < 100:
        return None
    g0 = tc[0]
    gt = g0 + np.arange(int((tc[-1] - g0) / GRID)) * GRID
    a = np.interp(gt, tc, ec)
    lo, hi = gt[0] + guess - span, gt[-1] + guess + span
    bt = np.arange(max(te[0], lo), min(te[-1], hi), GRID)
    if len(bt) < len(a):
        return None
    b = np.interp(bt, te, ee)
    a0 = a - a.mean()
    bz = b - b.mean()
    corr = fftconvolve(bz, a0[::-1], "valid")          # k = 0 .. len(b)-len(a)
    ks = np.arange(len(corr))
    L = bt[0] - gt[0] + ks * GRID
    cs = np.concatenate([[0.0], np.cumsum(b)])
    cs2 = np.concatenate([[0.0], np.cumsum(b ** 2)])
    s1 = cs[ks + len(a)] - cs[ks]
    s2 = cs2[ks + len(a)] - cs2[ks]
    var = s2 - s1 ** 2 / len(a)
    # corr uses the global mean of b; a0 has zero mean, so corr equals the sum of a0 * b locally
    r = corr / np.sqrt(np.maximum(var, 1e-12) * (a0 ** 2).sum())
    r[np.abs(L - guess) > span] = -1
    m = int(np.argmax(r))
    if r[m] < 0.3 or m in (0, len(r) - 1):
        return None
    y0, y1, y2 = r[m - 1], r[m], r[m + 1]
    den = y0 - 2 * y1 + y2
    d = 0.5 * (y0 - y2) / den if den < 0 else 0.0
    return float(L[m] + d * GRID), float(r[m])


class Emulation:
    """Host emulation of the music (tools/preview.py), cached per frame range in the work dir."""

    def __init__(self, reu, work):
        self.reu, self.work = Path(reu), Path(work)
        with self.reu.open("rb") as source:
            if source.read(8) != b"SIDNOEL1":
                raise ValueError(f"{reu} is not a SIDNOEL1 image")

    def window(self, f0, f1):
        """Mono float audio (48 kHz) for engine frames f0..f1 and its start time f0*T."""
        f0 = max(0, f0)
        for c in sorted(self.work.glob(f"emu-{self.reu.stem}-*-*.wav")):     # reuse a covering cache entry
            a, b = (int(v) for v in c.stem.rsplit("-", 2)[1:])
            if a <= f0 and b >= f1:
                f0, f1 = a, b
                break
        out = self.work / f"emu-{self.reu.stem}-{f0}-{f1}.wav"
        if not out.exists():
            log(f"emulating engine frames {f0}..{f1} ({(f1 - f0) * T:.0f} s) ...")
            start = (f0 + 0.5) / (PAL_CLOCK / FRAME_CYCLES)       # preview floors start*fps to f0
            tmp = out.with_suffix(".part.wav")
            subprocess.run([str(ROOT / ".venv/bin/python"), str(ROOT / "tools/preview.py"), str(self.reu),
                            "-o", str(tmp), "--start", f"{start:.9f}", "--loop",
                            "--seconds", f"{(f1 - f0) * T:.6f}"],
                           check=True, stdout=subprocess.DEVNULL, cwd=ROOT)
            tmp.rename(out)
        with wave.open(str(out)) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels())
        return a.astype(np.float32).mean(1) / 32768.0, f0 * T


def measure(cap, emu, rate0, guess, spans):
    """Lag of the capture audio in each 20 s window of the spans (capture seconds at nominal rate0)."""
    pts = []
    for s0, s1 in spans:
        e0 = int((s0 + guess) / T) - 80
        e1 = int((s1 + guess) / T) + 80
        emu_x, emu_t0 = emu.window(e0, e1)
        te, ee = envelope(emu_x, OUT_RATE, emu_t0)
        w0 = s0
        while w0 + 20.0 <= s1 + 1e-9:
            x = cap.read_audio(w0 * rate0, (w0 + 20.0) * rate0)
            tc, ec = envelope(x, rate0, w0)
            res = correlate(tc, ec, te, ee, guess, 1.0)
            if res is None:
                log(f"window {w0:.0f}-{w0 + 20:.0f} s: no correlation")
            else:
                pts.append(((w0 + w0 + 20.0) / 2, res[0], res[1]))
                log(f"window {w0:.0f}-{w0 + 20:.0f} s: lag {res[0]:.4f} s  r={res[1]:.3f}")
            w0 += 20.0
    return pts


# ---------------------------------------------------------------- sync estimation

def estimate_sync(cap, work, args):
    f0, f0_src = cap.engine_frame0(args.engine_frame0)
    rate0 = float(cap.wav_rate)
    r_len = cap.samples / (cap.n * T)               # audio samples per second of video
    emu = Emulation(args.music or cap.reu, work)
    guess = f0 * T
    dur = cap.samples / rate0
    spans = [(0.0, dur)] if dur <= 240 else [(0.0, 120.0), (dur - 120.0, dur)]
    pts = measure(cap, emu, rate0, guess, spans)
    good = [p for p in pts if p[2] >= 0.5]
    if len(good) < 2:
        raise SystemExit("envelope correlation failed; give --audio-offset-ms and --audio-rate")
    t = np.array([p[0] for p in good])
    L = np.array([p[1] for p in good])
    A = np.vstack([np.ones_like(t), t]).T
    for _ in range(2):                              # drop gross outliers (>3 sigma and >10 ms)
        c, s = np.linalg.lstsq(A, L, rcond=None)[0]
        res = L - (c + s * t)
        keep = np.abs(res) <= max(0.01, 3 * res.std())
        if keep.all() or keep.sum() < 3:
            break
        t, L, A = t[keep], L[keep], A[keep]
    c, s = np.linalg.lstsq(A, L, rcond=None)[0]     # lag(t) = c + s*t, s = rate0/R - 1
    res = L - (c + s * t)
    span_s = float(t.max() - t.min())
    rate_env = rate0 / (1 + s)
    rate_sd = rate0 * float(res.std() / np.sqrt(((t - t.mean()) ** 2).sum()))
    nominal = cap.report.get("audio", {}).get("sample_rate") or rate0
    if args.audio_rate:
        rate, how = args.audio_rate, "--audio-rate"
    elif span_s >= 60:
        # the lag of the capture audio against the engine clock, as a function of capture time,
        # has slope rate0/R - 1; over a long capture this is far tighter than counting frames
        # (one frame in 6015 is 166 ppm, 8 Hz)
        rate, how = rate_env, f"envelope slope over {span_s:.0f} s (sd {rate_sd:.1f} Hz)"
    else:
        rate, how = nominal, "device nominal rate (too short for an envelope slope)"
    # lag at capture time 0 for the chosen rate: lag(t) = c0 + t*(rate0/rate - 1)
    c0 = float(np.mean(L - t * (rate0 / rate - 1)))
    sync = dict(
        capture=str(cap.dir), video_frames=cap.n, video_seconds=cap.n * T, audio_samples=cap.samples,
        wav_header_rate=cap.wav_rate, report_sample_rate=cap.report.get("audio", {}).get("sample_rate"),
        rate_from_length=r_len, rate_from_envelope_slope=rate_env, rate_from_envelope_slope_sd=rate_sd,
        length_rate_quantisation_hz=r_len / cap.n, envelope_span_s=span_s, rate_used=rate, rate_source=how,
        engine_frame0=f0, engine_frame0_source=f0_src,
        wallclock_audio_minus_video_first_packet_ms=1000 * (
            cap.report.get("audio", {}).get("first_monotonic", 0) - cap.report.get("video", {}).get("first_monotonic", 0)),
        envelope_windows=[dict(t=float(a), lag=float(b), r=float(r)) for a, b, r in pts],
        envelope_fit_residual_sd_ms=float(res.std() * 1000), lag_at_audio_t0_s=c0,
        av_trim_ms=args.av_trim_ms,
        # audio sample 0 sits at engine time c0; video frame 0 at engine time f0*T
        audio_start_vs_video0_s=c0 - f0 * T + args.av_trim_ms / 1000.0,
        audio_offset_source="envelope correlation")
    if args.audio_offset_ms is not None:
        sync["audio_start_vs_video0_s"] = args.audio_offset_ms / 1000.0
        sync["audio_offset_source"] = "--audio-offset-ms"
    return sync


# ---------------------------------------------------------------- encoding

def audio_filter(sync, start, nframes, source_samples=None):
    """Filter chain giving 48 kHz audio of exactly nframes*T, placed against the video."""
    rate = sync["rate_used"]
    rate_int = int(round(rate))
    delta = sync["audio_start_vs_video0_s"]       # time of input sample 0 relative to video frame 0
    mid = (start + nframes / 2) * T
    n_mid = (mid - delta) * rate
    # asetrate is integer: centre the residual rate error on the middle of the clip
    shift = delta - start * T + n_mid * (1.0 / rate - 1.0 / rate_int)
    total = int(round(nframes * T * OUT_RATE))
    if source_samples is not None:
        first = int(round(-shift * OUT_RATE))
        available = source_samples * OUT_RATE // rate_int
        if first < 0 or first + total > available:
            raise RuntimeError("the repeated cycle extends outside the recorded audio")
    chain = [f"asetrate={rate_int}", f"aresample={OUT_RATE}"]
    if shift < 0:
        chain += [f"atrim=start_sample={int(round(-shift * OUT_RATE))}", "asetpts=N/SR/TB"]
    elif shift > 0:
        pad = int(round(shift * OUT_RATE))
        chain.append(f"adelay={pad}S|{pad}S")
    chain += [f"apad=whole_len={total}", f"atrim=end_sample={total}"]
    return ",".join(chain), total, rate_int


def load_crt(path, start, nframes, with_intro=False):
    """The CRT rendering description (capture/crt_render.py crt.json), checked against the export range."""
    crt = json.loads(Path(path).read_text())
    m = crt["match"]
    head = crt.get("intro_frames", 0)
    if with_intro and head != intro.INTRO_FRAMES:
        raise SystemExit(f"{path} has no intro head of {intro.INTRO_FRAMES} frames (crt_render.py --intro)")
    if with_intro and crt.get("intro_check", {}).get("problems", [1]):
        raise SystemExit(f"{path}: the intro head of the CRT recording is not verified")
    if crt["start_frame"] != start or crt["frames"] != nframes or m["problems"] or m["matched"] != nframes:
        raise SystemExit(f"{path} does not prove capture frames {start}+{nframes}: start {crt['start_frame']}, "
                         f"frames {crt['frames']}, matched {m['matched']}, problems {len(m['problems'])}")
    if (crt["width"], crt["height"]) != (OUT_W, OUT_H):
        raise SystemExit(f"{path} is {crt['width']}x{crt['height']}, the export needs {OUT_W}x{OUT_H}")
    return crt


def crt_frame_runs(crt, lo, hi):
    """Runs (first, last) of consecutive recorded indices that hold cycle frames lo..hi-1, from the match's
    offset runs (a run's offset is recorded index minus cycle frame)."""
    runs = crt.get("match", {}).get("offset_runs") or [[0, crt["recording_first"]]]
    out = []
    for i, (k0, off) in enumerate(runs):
        k1 = runs[i + 1][0] if i + 1 < len(runs) else hi
        a, b = max(k0, lo), min(k1, hi)
        if a < b:
            out.append((a + off, b - 1 + off))
    return out


def crt_recorded_index(crt, k):
    for a, b in crt_frame_runs(crt, k, k + 1):
        return a
    raise SystemExit(f"no recorded frame for cycle frame {k}")


def video_input(crt, nframes, with_intro=False):
    """ffmpeg input arguments, whether they read stdin, and the video filter.

    With the intro, the CRT recording holds the intro head (the cycle's first intro.INTRO_FRAMES frames with
    the intro applied) at intro_first, before the plain cycle at recording_first."""
    if crt is None:
        vf = (f"scale={W * SCALE}:{H * SCALE}:flags=neighbor:out_color_matrix=bt709:out_range=tv,"
              f"pad={OUT_W}:{OUT_H}:{(OUT_W - W * SCALE) // 2}:{(OUT_H - H * SCALE) // 2}:black,format=yuv420p")
        return ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", FPS, "-i", "-"], True, vf
    # Frames are selected by number through crt_frame_runs (duplicated recorded frames are not selected), then
    # given exact PAL timestamps, so cycle frame k is at k / PAL frame rate like the audio sample positions.
    lo = intro.INTRO_FRAMES if with_intro else 0
    parts = [f"between(n,{a},{b})" for a, b in crt_frame_runs(crt, lo, nframes)]
    if with_intro:
        head, n_head = crt["intro_first"], crt["intro_frames"]
        parts.insert(0, f"between(n,{head},{head + n_head - 1})")
    vf = f"select='{'+'.join(parts)}',setpts=N*{FRAME_CYCLES}/{PAL_CLOCK}/TB,format=yuv420p"
    return ["-i", crt["recording"]], False, vf


def encode(cap, sync, out, start, nframes, crt=None, with_intro=False, keyframe=None):
    """Encode one segment (video + audio) to out; with_intro opens it with capture/intro.py. keyframe: a frame
    number that must start a closed GOP, so the video can be cut there by stream copy."""
    af, _, _ = audio_filter(sync, start, nframes)
    if with_intro:
        af += f",afade=t=in:d={AUDIO_FADE_S}"
    vin, from_stdin, vf = video_input(crt, nframes, with_intro)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *vin,
           "-i", str(cap.dir / "audio.wav"),
           "-map", "0:v", "-map", "1:a",
           "-vf", vf, "-af", af, "-r", FPS, "-fps_mode", "cfr", "-frames:v", str(nframes),
           *(["-force_key_frames", f"expr:eq(n,{keyframe})"] if keyframe else []),
           "-c:v", "libx264", "-preset", os.environ.get("X264_PRESET", "slow"), "-crf", "16", "-g", "100", "-pix_fmt", "yuv420p",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
           "-video_track_timescale", str(PAL_CLOCK),
           "-c:a", "aac", "-b:a", "320k", "-ar", str(OUT_RATE), "-ac", "2",
           "-movflags", "+faststart", str(out)]
    if not from_stdin:
        if subprocess.run(cmd).returncode:
            raise SystemExit("ffmpeg failed")
        return
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for k, rgb in enumerate(stream_rgb(cap, start, nframes)):
            if with_intro:
                rgb = intro.intro_frame(rgb, k)
            p.stdin.write(rgb.tobytes())
    finally:
        p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")


def run(cmd):
    subprocess.run(cmd, check=True)


def head_frames():
    """Length of the intro copy's own encode: the intro rounded up to whole GOPs (-g 100)."""
    return -(-intro.INTRO_FRAMES // 100) * 100


def encode_repeat(cap, sync, out, start, nframes, repeat, work, crt=None, with_intro=False):
    """N copies of the cycle; with the intro, the first copy is segment-intro.mp4 (the single-cycle edition).

    The cycle is encoded once. With the intro, only the head (head_frames(), the intro rounded up to whole GOPs)
    is encoded a second time with the intro applied; the intro copy is that head followed by the plain encode
    from frame head_frames() on, cut at a forced keyframe by stream copy, so its later frames are the plain
    copy's frames bit for bit (until December 2026 the whole cycle was encoded twice)."""
    seg = work / "segment.mp4"
    k_head = head_frames() if with_intro else None
    encode(cap, sync, seg, start, nframes, crt, keyframe=k_head)
    timescale = ["-video_track_timescale", str(PAL_CLOCK)]

    def video_only(src, dst):
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-map", "0:v", "-c", "copy", *timescale,
             str(dst)])
        return dst
    plain = video_only(seg, work / "segment-video.mp4")
    vids = [plain]
    if with_intro:
        encode(cap, sync, work / "head-intro.mp4", start, k_head, crt, with_intro=True)
        head = video_only(work / "head-intro.mp4", work / "head-intro-video.mp4")
        hl = work / "intro-concat.txt"
        hl.write_text(f"file '{head.name}'\nduration {k_head * T:.6f}\n"
                      f"file '{plain.name}'\ninpoint {k_head * T:.6f}\n")
        vid = work / "segment-intro-video.mp4"
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(hl), "-c", "copy",
             *timescale, str(vid)])
        vids.insert(0, vid)
    order = [vids[0]] + [vids[-1]] * (repeat - 1)
    lst = work / "concat.txt"
    lst.write_text("".join(f"file '{v.name}'\nduration {nframes * T:.6f}\n" for v in order))
    vcat = work / "video-repeat.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
         *timescale, str(vcat)])
    af, total, _ = audio_filter(sync, start, nframes)
    pcm = work / "segment-audio.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(cap.dir / "audio.wav"), "-af", af,
         "-c:a", "pcm_s16le", str(pcm)])
    acat = work / "audio-repeat.m4a"
    first = pcm
    if with_intro:
        # ffmpeg restarts filters at every -stream_loop pass, so the fade gets its own first copy
        first = work / "segment-audio-intro.wav"
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(pcm), "-af", f"afade=t=in:d={AUDIO_FADE_S}",
             "-c:a", "pcm_s16le", str(first)])
    if with_intro:                                  # the single-cycle edition: intro video and faded audio
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vids[0]), "-i", str(first), "-map", "0:v",
             "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", str(OUT_RATE), "-ac", "2",
             *timescale, "-movflags", "+faststart", str(work / "segment-intro.mp4")])
    alst = work / "audio-concat.txt"
    alst.write_text(f"file '{first.name}'\n" + f"file '{pcm.name}'\n" * (repeat - 1))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(alst),
         "-c:a", "aac", "-b:a", "320k", "-ar", str(OUT_RATE), str(acat)])
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(vcat), "-i", str(acat), "-map", "0:v", "-map", "1:a",
         "-c", "copy", *timescale, "-movflags", "+faststart", str(out)])


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration,nb_frames,time_base",
                        "-show_entries", "format=duration", "-of", "json", str(path)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def verify_video_cadence(mp4, video, nframes, repeat):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts",
         "-of", "default=noprint_wrappers=1:nokey=1", str(mp4)],
        capture_output=True, text=True, check=True,
    )
    pts = np.sort(np.array(result.stdout.split(), dtype=np.int64))
    expected_count = nframes * repeat
    if len(pts) != expected_count or video["time_base"] != f"1/{PAL_CLOCK}":
        raise RuntimeError(f"wrong picture count or video clock: {len(pts)}/{expected_count}, {video['time_base']}")
    spacing_error = np.abs(np.diff(pts) - FRAME_CYCLES)
    # Segment starts pass through the concat demuxer's microsecond timebase.
    limits = np.zeros_like(spacing_error)
    limits[nframes - 1::nframes] = 2
    if pts[0] != 0 or np.any(spacing_error > limits):
        raise RuntimeError("video has an unexpected starting timestamp or picture spacing")
    error = np.abs(pts - FRAME_CYCLES * np.arange(expected_count))
    return int(error.max())


def verify_audio_joins(mp4, segment, repeat):
    """Compare the encoded audio across each join to the uncompressed loop."""
    with wave.open(str(segment)) as pcm:
        n = pcm.getnframes()
        half = min(round(OUT_RATE * 0.25), n // 2)
        pcm.setpos(n - half)
        tail = pcm.readframes(half)
        pcm.rewind()
        expected = np.frombuffer(tail + pcm.readframes(half), "<i2").astype(np.float64)
    command = ["ffmpeg", "-xerror", "-v", "error", "-i", str(mp4), "-map", "0:a:0",
               "-c:a", "pcm_s16le", "-ar", str(OUT_RATE), "-ac", "2", "-f", "s16le", "pipe:1"]
    result = []
    # Decode continuously so an AAC packet seek cannot shift the samples
    # around a join. Skip unneeded PCM in chunks without storing it.
    with subprocess.Popen(command, stdout=subprocess.PIPE) as decoder, decoder.stdout as decoded:
        offset = 0
        for join in range(1, repeat):
            start = (n * join - half) * 4
            while offset < start:
                chunk = decoded.read(min(1 << 20, start - offset))
                if not chunk:
                    raise RuntimeError(f"audio ended before repeat join {join}")
                offset += len(chunk)
            raw = decoded.read(2 * half * 4)
            offset += len(raw)
            received = np.frombuffer(raw, "<i2").astype(np.float64)
            if len(received) != len(expected):
                raise RuntimeError(f"audio ended during repeat join {join}")
            block = OUT_RATE // 100 * 2  # ten milliseconds, stereo
            errors = []
            for i in range(0, len(expected), block):
                reference = expected[i:i + block]
                difference = received[i:i + block] - reference
                floor = 64 * np.sqrt(len(reference))
                errors.append(float(np.linalg.norm(difference) / max(np.linalg.norm(reference), floor)))
            # A single packet's worth of missing audio is visible at this scale.
            error = max(errors)
            if error > 0.45:
                raise RuntimeError(f"audio join {join} differs from its PCM source by {error:.1%} RMS over 10 ms")
            result.append(dict(join=join, time_s=n * join / OUT_RATE, max_relative_rms_error=error))
        for _ in iter(lambda: decoded.read(1 << 20), b""):
            pass
        if decoder.wait():
            raise RuntimeError("could not decode the full exported audio track")

    return result


def make_crt_thumbnail(crt, frame, out, crop):
    """1280x720 from the CRT rendering: a region `crop` = (x, y, width) of the picture, in C64 pixels.

    The height follows from 16:9 in the rendering's own pixels, so the PAL pixel aspect of the CRT picture is
    kept (the rendering's C64 pixels are not square: picture_box is 2912 x 2048 for 384 x 256)."""
    x, y, w, h = crt["picture_box"]
    sx, sy = w / W, h / H
    cw = int(round(min(crop[2], W) * sx))
    ch = int(round(cw * 9 / 16))
    if ch > h:
        ch = h
        cw = int(round(ch * 16 / 9))
    x0 = min(max(0, int(round(crop[0] * sx))), w - cw)
    y0 = min(max(0, int(round(crop[1] * sy))), h - ch)
    t = crt_recorded_index(crt, frame) * FRAME_CYCLES / PAL_CLOCK
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.4f}", "-i", crt["recording"], "-frames:v", "1",
         "-vf", f"crop={cw}:{ch}:{x + x0}:{y + y0},scale=1280:720:flags=lanczos", str(out)])


def make_thumbnail(cap, frame, out, crop):
    """1280x720: a 16:9 region `crop` = (x, y, width) of the 384x256 picture, nearest-neighbour scaled."""
    rgb = next(stream_rgb(cap, frame, 1))
    cw = min(crop[2], W)
    ch = min(H, int(round(cw * 9 / 16)))
    x0 = min(max(0, crop[0]), W - cw)
    y0 = min(max(0, crop[1]), H - ch)
    Image.fromarray(rgb[y0:y0 + ch, x0:x0 + cw]).resize((1280, 720), Image.NEAREST).save(out)


# ---------------------------------------------------------------- verification

def verify(cap, sync, mp4, start, nframes, repeat, work, args):
    """Duration check, and envelope correlation of the MP4's audio at the clip start and end."""
    info = probe(mp4)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    expect = nframes * repeat * T
    res = dict(expected_video_s=expect, mp4_format_s=float(info["format"]["duration"]),
               mp4_video_s=float(v["duration"]), mp4_audio_s=float(a["duration"]),
               video_frames=int(v.get("nb_frames", 0)),
               duration_error_ms=(float(v["duration"]) - expect) * 1000.0)
    res["video_cadence_error_ticks"] = verify_video_cadence(mp4, v, nframes, repeat)
    if abs(res["mp4_audio_s"] - expect) > T or abs(res["mp4_video_s"] - expect) > T:
        raise RuntimeError(f"unexpected audio or video duration: {res}")
    if repeat > 1:
        res["audio_joins"] = verify_audio_joins(mp4, work / "segment-audio.wav", repeat)
    wav = work / "mp4-audio.wav"
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp4), "-vn", "-ac", "2", "-ar", str(OUT_RATE),
         "-t", str(nframes * T), "-c:a", "pcm_s16le", str(wav)])
    with wave.open(str(wav)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(np.float32).mean(1) / 32768.0
    emu = Emulation(args.music or cap.reu, work)
    expected = (sync["engine_frame0"] + start) * T       # engine time of mp4 time 0
    secs = min(len(x) / OUT_RATE, nframes * T)       # first copy only in an N x master
    win = min(30.0, secs / 2)
    out = {}
    for name, (s0, s1) in dict(start=(0.0, win), end=(secs - win, secs)).items():
        # in an N x master the second half is another engine segment: compare within the first segment
        e0 = int((s0 + expected) / T) - 80
        e1 = int((s1 + expected) / T) + 80
        emu_x, emu_t0 = emu.window(e0, e1)
        te, ee = envelope(emu_x, OUT_RATE, emu_t0)
        tc, ec = envelope(x[int(s0 * OUT_RATE):int(s1 * OUT_RATE)], OUT_RATE, s0)
        r = correlate(tc, ec, te, ee, expected, 1.0)
        out[name] = None if r is None else dict(lag=r[0], r=r[1], residual_ms=(r[0] - expected) * 1000.0)
    res["envelope"] = out
    if out["start"] and out["end"]:
        res["offset_change_ms"] = out["end"]["residual_ms"] - out["start"]["residual_ms"]
    return res


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("capture", type=Path, help="capture directory (frames/, palettes.npy, audio.wav, report.json)")
    ap.add_argument("output", type=Path, help="output .mp4")
    ap.add_argument("--start-frame", type=int, default=0)
    ap.add_argument("--frames", type=int, help="number of video frames (default: to the end)")
    ap.add_argument("--repeat", type=int, default=1, help="N x master by concat of the encoded segment")
    ap.add_argument("--thumbnail", type=Path, help="write a 1280x720 thumbnail PNG")
    ap.add_argument("--thumb-frame", type=int, help="capture frame for the thumbnail (default: start frame)")
    ap.add_argument("--thumb-crop", default="0,24,384",
                    help="x,y[,width] of the 16:9 thumbnail region in C64 pixels (default 0,24,384: the full width, "
                         "with the tree, the candles and their glow, the fireplace, the window and both armchairs; "
                         "0,16,384 cut the armchairs lower; 36,50,320 was the fire close-up)")
    ap.add_argument("--music", type=Path, help="music REU for the emulation (default: report.json reu)")
    ap.add_argument("--engine-frame0", type=int, help="engine frame of video frame 0")
    ap.add_argument("--audio-rate", type=float, help="override the audio sample rate")
    ap.add_argument("--audio-offset-ms", type=float, help="skip the envelope offset: audio start vs video frame 0")
    ap.add_argument("--av-trim-ms", type=float, default=0.0, help="constant correction added to the measured offset")
    ap.add_argument("--sync-only", action="store_true", help="measure and write the sidecar, no encoding")
    ap.add_argument("--verify", action="store_true", help="after encoding: duration and start/end A/V check")
    ap.add_argument("--single-output", type=Path,
                    help="with --repeat N: also keep the encoded one-cycle segment as this MP4 (verified too)")
    ap.add_argument("--work", type=Path, help="work directory (emulation cache; default: temporary)")
    ap.add_argument("--crt", type=Path, help="crt.json of capture/crt_render.py: take the picture from that CRT rendering")
    ap.add_argument("--intro", action=argparse.BooleanOptionalAction, default=False,
                    help="open the video (the first copy with --repeat) with capture/intro.py")
    args = ap.parse_args()

    cap = Capture(args.capture)
    nframes = args.frames if args.frames is not None else cap.n - args.start_frame
    if args.repeat < 1:
        ap.error("--repeat must be positive")
    if nframes < 1 or args.start_frame < 0 or args.start_frame + nframes > cap.n:
        raise SystemExit(f"frames {args.start_frame}+{nframes} outside the capture ({cap.n})")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    if args.work:
        work = args.work
        work.mkdir(parents=True, exist_ok=True)
    else:
        tmp = tempfile.TemporaryDirectory(prefix="release_export_")
        work = Path(tmp.name)
    sidecar = args.output.with_suffix(".sync.json")
    sync = estimate_sync(cap, work, args)
    audio_samples = cap.samples if args.verify and args.repeat > 1 else None
    af, total, rate_int = audio_filter(sync, args.start_frame, nframes, source_samples=audio_samples)
    sync.update(start_frame=args.start_frame, frames=nframes, repeat=args.repeat, fps=FPS,
                fps_value=PAL_CLOCK / FRAME_CYCLES, audio_filter=af, asetrate_integer=rate_int,
                resample_rate_error_ppm=(rate_int / sync["rate_used"] - 1) * 1e6)
    sidecar.write_text(json.dumps(sync, indent=2) + "\n")
    log(f"audio rate {sync['rate_used']:.3f} Hz ({sync['rate_source']}); length-based "
        f"{sync['rate_from_length']:.3f}, envelope slope {sync['rate_from_envelope_slope']:.3f}; audio starts "
        f"{sync['audio_start_vs_video0_s'] * 1000:.1f} ms after video frame 0")
    crt = load_crt(args.crt, args.start_frame, nframes, args.intro) if args.crt else None
    if crt:
        sync["crt"] = {k: crt[k] for k in ("recording", "recording_first", "obs_version", "c64stream", "filter",
                                           "encoder", "match", "scanline_peak") if k in crt}
        sidecar.write_text(json.dumps(sync, indent=2) + "\n")
    if args.thumbnail:
        crop = [int(v) for v in args.thumb_crop.split(",")]
        if len(crop) == 2:
            crop.append(320)
        thumb = args.thumb_frame if args.thumb_frame is not None else args.start_frame
        if crt:
            if not args.start_frame <= thumb < args.start_frame + nframes:
                raise SystemExit("--thumb-frame must lie in the exported frames with --crt")
            make_crt_thumbnail(crt, thumb - args.start_frame, args.thumbnail, crop)
        else:
            make_thumbnail(cap, thumb, args.thumbnail, crop)
    if args.sync_only:
        return
    if args.repeat > 1:
        encode_repeat(cap, sync, args.output, args.start_frame, nframes, args.repeat, work, crt, args.intro)
        if args.single_output:
            shutil.copyfile(work / ("segment-intro.mp4" if args.intro else "segment.mp4"), args.single_output)
    else:
        encode(cap, sync, args.output, args.start_frame, nframes, crt, args.intro)
    if args.verify:
        sync["verify"] = verify(cap, sync, args.output, args.start_frame, nframes, args.repeat, work, args)
        if args.repeat > 1 and args.single_output:
            sync["verify_single"] = verify(cap, sync, args.single_output, args.start_frame, nframes, 1, work, args)
        sidecar.write_text(json.dumps(sync, indent=2) + "\n")
        log(json.dumps(sync["verify"], indent=2))
    print(json.dumps(dict(mp4=str(args.output), sidecar=str(sidecar), rate=sync["rate_used"],
                          audio_start_vs_video0_s=sync["audio_start_vs_video0_s"])))


if __name__ == "__main__":
    main()
