#!/usr/bin/env python3
"""Measurements behind docs/reviews/multisid-1.0.1.md: why ten SIDs can sound like one.

Subcommands (all read a SIDNOEL1 stream and the SIDWave master score, never touch hardware):

  lines   voices sounding at once and independent lines per carol, from the register stream (no emulation)
  idiom   instrument techniques per region, from the master score
  levels  host reSIDfp excerpts per carol: per-SID RMS, stereo L/R and correlation, inaudible gated SIDs;
          writes per-SID stem WAVs for the four reference excerpts

  .venv/bin/python tools/multisid_report.py lines build/cycle.reu build/master.yaml
  nice -n 19 .venv/bin/python tools/multisid_report.py levels build/cycle.reu build/master.yaml --stems build/stems-1.0.1

Doubles are found per 5 s window from voice pairs: the gate patterns of two voices overlap (IoU >= 0.6) and the pitch
classes agree on >= 80% of the shared frames, at lag 0 (unison/octave copy) or at a lag of 1-64 frames (echo).
"""
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path

import numpy as np

FPS = 985248 / 19656
NREG = 250
WIN = 250                       # frames per analysis window (5 s)
MAXLAG = 64
# Region first sections, and the first section of the second carol (None: one carol in the region).
REGION_FIRST = ["e-intro", "h-intro", "n-solo", "w-clock", "b-cell", "w-intro", "hn-intro", "g-intro", "f-prelude",
                "r-intro"]
CAROLS = [
    ("Jingle Bells", "Deck the Halls (+ Jingle reprise)"),
    ("Good King Wenceslas", "O Tannenbaum"),
    ("The First Noel", "Hark! (coda)"),
    ("We Wish You", "Jolly Old St Nicholas (+ augmentation)"),
    ("Carol of the Bells", "Ding Dong Merrily"),
    ("God Rest Ye", "I Saw Three Ships"),
    ("O Holy Night", None),
    ("Angels We Have Heard", None),
    ("Adeste Fideles", "Away in a Manger"),
    ("Silent Night", "Joy to the World (coda)"),
]
SECOND_CAROL = {0: ("e-deck",), 1: ("h-tb1", "h-tb2", "h-tb3", "h-coda"), 2: ("n-hark",),
                3: ("w-jolly", "w-augment", "w-ladder", "w-outro"), 4: ("b-ding1", "b-ding2", "b-inter", "b-ding3",
                                                                       "b-ding4", "b-coda"),
                5: ("w-link", "w-ships1", "w-ships2", "w-ships3"), 8: ("f-cradle1", "f-cradle2"),
                9: ("r-goodnight", "r-rest")}
ATTACK_S = [.002, .008, .016, .024, .038, .056, .068, .080, .100, .250, .500, .800, 1.0, 3.0, 5.0, 8.0]
DECAY_S = [.006, .024, .048, .072, .114, .168, .204, .240, .300, .750, 1.5, 2.4, 3.0, 9.0, 15.0, 24.0]


# ---------------------------------------------------------------------------------------------------------------------
# Stream and score

def read_stream(path):
    d = Path(path).read_bytes()
    if d[:8] != b"SIDNOEL1":
        raise ValueError("not a SIDNOEL1 image")
    n = int.from_bytes(d[9:12], "little")
    off = int.from_bytes(d[12:15], "little")
    ln = int.from_bytes(d[15:18], "little")
    return d[off:off + ln], n


def decode(stream: bytes, nframes: int) -> np.ndarray:
    """Register file after every frame: uint8 array (nframes, 250)."""
    regs = np.zeros((nframes, NREG), np.uint8)
    cur = bytearray(NREG)
    f, i, n = 0, 0, len(stream)
    while i < n and f < nframes:
        c = stream[i]
        if c == 0xFE:
            break
        if c == 0xFF:
            regs[f] = cur
            f += 1
            i += 1
            continue
        cur[c] = stream[i + 1]
        i += 2
    return regs


def sections(doc):
    """[(name, start_frame, frames)] from the master timeline (tempo and meter reset per section)."""
    def bb(m):
        if isinstance(m, dict):
            m = m["sig"]
        if isinstance(m, int):
            return m
        a, b = str(m).split("/")
        return int(a) * 4 / int(b)
    t, out = 0.0, []
    for s in doc["timeline"]:
        tempo, meter = s.get("tempo", doc["tempo"]), s.get("meter", doc["meter"])
        f = s["bars"] * bb(meter) * 60 * FPS / tempo
        out.append((s["section"], round(t), round(f)))
        t += f
    return out


def stem(name):
    return re.sub(r"-\d+$", "", name)


def carol_spans(secs):
    """[(region 1-10, carol label, [(start, end)])] with the frame spans of each carol (second carols may be
    discontiguous, as in Region 6)."""
    region, bounds = -1, []
    for name, start, fr in secs:
        if region + 1 < len(REGION_FIRST) and stem(name) == REGION_FIRST[region + 1]:
            region += 1
        bounds.append((region, name, start, start + fr))
    def merge(spans):
        out = []
        for a, b in spans:
            if out and out[-1][1] == a:
                out[-1] = (out[-1][0], b)
            else:
                out.append((a, b))
        return out

    out = []
    for r, (a, b) in enumerate(CAROLS):
        rows = [x for x in bounds if x[0] == r]
        second = SECOND_CAROL.get(r, ())
        spanB = [x for x in rows if any(x[1].startswith(p) for p in second)]
        spanA = [x for x in rows if x not in spanB]
        out.append((r + 1, a, merge([(x[2], x[3]) for x in spanA])))
        if b:
            out.append((r + 1, b, merge([(x[2], x[3]) for x in spanB])))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Voice state

def voice_arrays(regs: np.ndarray):
    """Per voice (30) and frame: gate, waveform nibble, midi pitch (float), AD, SR; per SID: volume, route, mode."""
    n = len(regs)
    gate = np.zeros((30, n), bool)
    wave = np.zeros((30, n), np.uint8)
    midi = np.zeros((30, n), np.float32)
    ad = np.zeros((30, n), np.uint8)
    sr = np.zeros((30, n), np.uint8)
    test = np.zeros((30, n), bool)
    for v in range(30):
        b = (v // 3) * 25 + 7 * (v % 3)
        ctrl = regs[:, b + 4]
        gate[v] = ctrl & 1
        test[v] = (ctrl & 8) != 0
        wave[v] = ctrl >> 4
        fr = regs[:, b].astype(np.int64) | regs[:, b + 1].astype(np.int64) << 8
        hz = fr * 985248 / 2 ** 24
        with np.errstate(divide="ignore"):
            midi[v] = np.where(hz > 0, 69 + 12 * np.log2(np.maximum(hz, 1e-3) / 440), 0)
        ad[v], sr[v] = regs[:, b + 5], regs[:, b + 6]
    vol = np.stack([regs[:, s * 25 + 24] & 15 for s in range(10)])
    return dict(gate=gate, wave=wave, midi=midi, ad=ad, sr=sr, test=test, vol=vol)


def envelope(va, threshold=0.1):
    """Approximate ADSR envelope per voice and frame (exponential decay/release, 48 dB over the table time)."""
    gate, ad, sr = va["gate"], va["ad"], va["sr"]
    n = gate.shape[1]
    env = np.zeros((30, n), np.float32)
    atk = np.array(ATTACK_S)[ad >> 4]
    dec = np.array(DECAY_S)[ad & 15]
    sus = (sr >> 4) / 15.0
    rel = np.array(DECAY_S)[sr & 15]
    dt = 1 / FPS
    k = math.log(256)
    e = np.zeros(30)
    phase = np.zeros(30, int)           # 0 idle/release, 1 attack, 2 decay/sustain
    prev = np.zeros(30, bool)
    for t in range(n):
        g = gate[:, t]
        rise = g & ~prev
        fall = ~g & prev
        phase[rise] = 1
        phase[fall] = 0
        att = phase == 1
        e = np.where(att, e + dt / atk[:, t], e)
        done = att & (e >= 1)
        e[done] = 1.0
        phase[done] = 2
        dc = phase == 2
        tgt = sus[:, t]
        e = np.where(dc, np.maximum(tgt, e * np.exp(-k * dt / dec[:, t])), e)
        rl = phase == 0
        e = np.where(rl, e * np.exp(-k * dt / rel[:, t]), e)
        env[:, t] = e
        prev = g
    return env


def pitch_class(va, v):
    """Pitch class per frame (0-11), -2 for noise, -1 for silent (no gate, no waveform, test bit)."""
    w = va["wave"][v]
    pc = np.round(va["midi"][v]).astype(np.int64) % 12
    pc = np.where(w & 8, -2, pc)
    on = va["gate"][v] & (w != 0) & ~va["test"][v]
    return np.where(on, pc, -1).astype(np.int8)


def _onsets(g):
    return np.nonzero(g & ~np.concatenate([[False], g[:-1]]))[0]


def window_relations(gates, pcs, active, midis):
    """Pair relations in one window. gates/pcs/midis: (30, n). Returns [(a, b, kind, lag)] where voice b copies a.
    kind: 'unison' or 'octave' (lag 0), 'echo' (lag 1-64 frames), 'rhythm' (same rhythm, different pitch).
    Candidate lags come from the onset differences of b against the preceding onsets of a."""
    n = gates.shape[1]
    voices = [v for v in range(30) if active[v]]
    ons = {v: _onsets(gates[v]) for v in voices}
    rel = []

    def score(a, b, lag):
        ga = np.zeros(n, bool)
        ga[lag:] = gates[a][:n - lag]
        gb = gates[b]
        both = ga & gb
        inter = int(both.sum())
        if inter < 20:
            return None
        iou = inter / int((ga | gb).sum())
        pa = np.full(n, -1, np.int8)
        pa[lag:] = pcs[a][:n - lag]
        agree = float((pa[both] == pcs[b][both]).mean())
        return iou, agree, both

    for b in voices:
        for a in voices:
            if a == b:
                continue
            cands = [0]
            ob, oa = ons[b], ons[a]
            if len(ob) and len(oa):
                idx = np.searchsorted(oa, ob, side="right") - 1
                ok = idx >= 0
                d = ob[ok] - oa[idx[ok]]
                d = d[(d >= 1) & (d <= MAXLAG)]
                if len(d) >= max(3, 0.5 * len(ob)):
                    cands.append(int(np.bincount(d).argmax()))
            best = None
            for lag in cands:
                r = score(a, b, lag)
                if r is None:
                    continue
                iou, agree, both = r
                if lag == 0 and agree < 0.8 and iou >= 0.8:
                    rel.append((a, b, "rhythm", 0))
                if iou >= (0.6 if lag == 0 else 0.5) and agree >= 0.8 and (best is None or iou * agree > best[0]):
                    best = (iou * agree, lag, both)
            if best:
                _, lag, both = best
                if lag == 0:
                    same = float((np.round(midis[a][both]) == np.round(midis[b][both])).mean())
                    rel.append((a, b, "unison" if same >= 0.8 else "octave", 0))
                else:
                    rel.append((a, b, "echo", lag))
    return rel


def components(edges):
    parent = list(range(30))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in edges:
        parent[find(a)] = find(b)
    return [find(i) for i in range(30)]


def analyse_lines(regs, va, env, spans):
    """Per window numbers; returns a list of dicts with the carol index."""
    n = regs.shape[0]
    sounding = (env >= 0.1) & (va["wave"] != 0) & (va["vol"][np.arange(30) // 3] > 0)
    pcs = np.stack([pitch_class(va, v) for v in range(30)])
    rows = []
    carol_of = np.full(n, -1)
    for k, (_, _, sp) in enumerate(spans):
        for a, b in sp:
            carol_of[a:min(b, n)] = k
    for w0 in range(0, n, WIN):
        w1 = min(n, w0 + WIN)
        if w1 - w0 < WIN // 2:
            continue
        k = int(np.bincount(carol_of[w0:w1] + 1).argmax()) - 1
        if k < 0:
            continue
        active = (va["gate"][:, w0:w1] & (pcs[:, w0:w1] != -1)).sum(axis=1) >= 25
        rel = window_relations(va["gate"][:, w0:w1], pcs[:, w0:w1], active, va["midi"][:, w0:w1])
        copy_edges = [(a, b) for a, b, kind, _ in rel if kind != "rhythm"]
        rhythm_edges = [(a, b) for a, b, kind, _ in rel]
        comp = components(copy_edges)
        comp_r = components(rhythm_edges)
        snd = sounding[:, w0:w1]
        nv = snd.sum(axis=0)
        lines = np.zeros(w1 - w0, int)
        layers = np.zeros(w1 - w0, int)
        for c in set(comp):
            lines += snd[[v for v in range(30) if comp[v] == c]].any(axis=0)
        for c in set(comp_r):
            layers += snd[[v for v in range(30) if comp_r[v] == c]].any(axis=0)
        noise = (snd & ((va["wave"][:, w0:w1] & 8) != 0)).sum(axis=0)
        sidact = np.stack([snd[3 * s:3 * s + 3].any(axis=0) for s in range(10)])
        kinds = {x: sum(1 for r in rel if r[2] == x) for x in ("unison", "octave", "echo", "rhythm")}
        gat = (va["gate"][:, w0:w1] & (va["wave"][:, w0:w1] != 0) & (va["vol"][np.arange(30) // 3, w0:w1] > 0))
        rows.append(dict(k=k, ng=gat.sum(axis=0), nv=nv, lines=lines, layers=layers, noise=noise, sidact=sidact, kinds=kinds,
                         active_sids=sidact.any(axis=1)))
    return rows


def pct(a, q):
    return float(np.percentile(a, q)) if len(a) else float("nan")


def summarise_lines(rows, spans):
    out = []
    for k, (region, label, _) in enumerate(spans):
        rs = [r for r in rows if r["k"] == k]
        if not rs:
            continue
        nv = np.concatenate([r["nv"] for r in rs]); li = np.concatenate([r["lines"] for r in rs])
        ng = np.concatenate([r["ng"] for r in rs])
        sa = np.concatenate([r["sidact"] for r in rs], axis=1)
        kinds = {x: sum(r["kinds"][x] for r in rs) for x in ("unison", "octave", "echo", "rhythm")}
        busy = nv > 0
        nsid = sa.sum(axis=0)
        out.append(dict(region=region, carol=label, frames=len(nv), voices_med=pct(nv[busy], 50),
                        voices_p90=pct(nv[busy], 90), lines_med=pct(li[busy], 50), lines_p90=pct(li[busy], 90),
                        gated_med=pct(ng[busy], 50), gated_p90=pct(ng[busy], 90),
                        sids_med=pct(nsid[busy], 50), sids_p90=pct(nsid[busy], 90),
                        le1sid=float((nsid[busy] <= 1).mean()), le3voices=float((nv[busy] <= 3).mean()),
                        sid_share=[float(sa[s].mean()) for s in range(10)], kinds=kinds,
                        le2=float((li[busy] <= 3).mean())))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Idiom

def idiom(doc):
    """Technique counts per region: defined instruments, and note events using each technique."""
    sec = sections(doc)
    region_of = {}
    reg = -1
    for name, _, _ in sec:
        if reg + 1 < len(REGION_FIRST) and stem(name) == REGION_FIRST[reg + 1]:
            reg += 1
        region_of[name] = reg + 1
    voices = {v["id"]: v for v in doc["voices"]}
    insts = doc["instruments"]
    use = {}                                    # (region, instrument) -> note events
    arp_chords = {}
    for s in doc["timeline"]:
        r = region_of[s["section"]]
        for layer, pname in s.get("layers", {}).items():
            if layer.startswith("u"):
                continue    # sampler voice
            pat = voices[int(layer[1:])]["patterns"][pname]
            g = pat["groove"]
            vinst = voices[int(layer[1:])].get("instrument", "plain")
            if isinstance(g, str):
                for tok in g.replace("(", " ").replace(")", " ").split():
                    if tok in ("~", "-") or tok.startswith("r"):
                        continue
                    m = re.search(r"@(\S+)", tok)
                    use[(r, m.group(1) if m else vinst)] = use.get((r, m.group(1) if m else vinst), 0) + 1
            else:
                for it in g:
                    if isinstance(it, dict):
                        key = (r, it.get("inst", vinst))
                        use[key] = use.get(key, 0) + 1
                        if "arp" in it:
                            arp_chords[r] = arp_chords.get(r, []) + [it.get("speed", 1)]
    feats = {}
    for name, ins in insts.items():
        wt = ins.get("wavetable")
        steps = wt.get("steps", []) if isinstance(wt, dict) else (wt or [])
        looped = bool(ins.get("loop") is not None or (isinstance(wt, dict) and wt.get("loop") is not None))
        notes = {st.get("note") for st in steps if st.get("note") is not None}
        waves = {st.get("wave") for st in steps if st.get("wave")}
        f = {
            "arp_loop": looped and len(steps) > 1,
            "wave_seq": len(steps) > 1 and len(waves) > 1,
            "attack_prog": len(steps) > 1 and not looped,
            "pwm": bool(ins.get("pulsetable")) and len(ins["pulsetable"].get("steps", ins["pulsetable"])) > 1
            if isinstance(ins.get("pulsetable"), dict) else bool(ins.get("pulsetable")),
            "filter": bool(ins.get("filtertable")),
            "filter_dyn": len(ins["filtertable"].get("steps", []) if isinstance(ins.get("filtertable"), dict)
                              else ins.get("filtertable") or []) > 1,
            "vibrato": bool(ins.get("vibrato")),
            "hard_restart": bool(ins.get("hard_restart")),
            "porta": bool(ins.get("portamento")),
            "legato": bool(ins.get("legato")),
            "ring_sync": any(st.get("ring") or st.get("sync") for st in steps),
            "noise": "noise" in str(ins.get("waveform")) or "noise" in waves,
        }
        f["plain"] = not any(v for k, v in f.items() if k not in ("noise", "filter", "filter_dyn")) and not f["filter_dyn"]
        feats[name] = f
    keys = ["plain", "arp_loop", "wave_seq", "attack_prog", "pwm", "filter", "filter_dyn", "vibrato", "hard_restart", "porta",
            "legato", "ring_sync", "noise"]
    res = []
    for r in range(1, 11):
        names = sorted({n for (rr, n) in use if rr == r and n in feats})
        notes = sum(c for (rr, n), c in use.items() if rr == r and n in feats)
        row = dict(region=r, instruments=len(names), notes=notes)
        for k in keys:
            row[k] = sum(1 for n in names if feats[n][k])
            row[k + "_notes"] = sum(c for (rr, n), c in use.items() if rr == r and n in feats and feats[n][k])
        row["arp_chords"] = len(arp_chords.get(r, []))
        row["arp_speeds"] = sorted(set(arp_chords.get(r, [])))
        res.append(row)
    return res


# ---------------------------------------------------------------------------------------------------------------------
# Emulation

PAN_CFG = [(1.0, 0.4)] * 4 + [(0.4, 1.0)] * 4 + [(0.75, 0.75)] * 2     # UltiSID 1 L3, UltiSID 2 R3, sockets C
PAN_HARD = [(1.0, 0.0)] * 4 + [(0.0, 1.0)] * 4 + [(0.707, 0.707)] * 2


def render_excerpt(args):
    """(label, start_frame, seconds, regs snapshot rows) -> per-SID float32 signals (10, samples), after 3 s warm-up."""
    from datetime import timedelta

    from pyresidfp import SoundInterfaceDevice
    from pyresidfp._pyresidfp import ChipModel
    label, f0, seconds, regs = args
    cyc, clock = 19656, 985248
    td = timedelta(seconds=cyc / clock)
    sids = [SoundInterfaceDevice(model=ChipModel.MOS8580, clock_frequency=clock, sampling_frequency=48000)
            for _ in range(10)]
    warm = 150
    nfr = int(seconds * FPS)
    first = max(0, f0 - warm)
    snap = regs[first - 1] if first > 0 else np.zeros(NREG, np.uint8)
    for s in range(10):
        base = s * 25
        order = [r for r in range(25) if r not in (4, 11, 18, 24)] + [4, 11, 18, 24]
        for r in order:
            sids[s].write_register(r, int(snap[base + r]))
    prev = snap.copy()
    out = [[] for _ in range(10)]
    for f in range(first, f0 + nfr):
        cur = regs[f]
        for i in np.nonzero(cur != prev)[0]:
            sids[i // 25].write_register(int(i % 25), int(cur[i]))
        prev = cur
        for s in range(10):
            x = np.asarray(sids[s].clock(td), dtype=np.float32) / 32768
            if f >= f0:
                out[s].append(x)
    return label, np.stack([np.concatenate(o) for o in out])


def level_stats(sig, gates_sid):
    """sig (10, N). gates_sid (10, sec) bool: SID has a sounding voice in that second."""
    n = sig.shape[1]
    sec = n // 48000
    rms = np.sqrt((sig[:, :sec * 48000].reshape(10, sec, 48000) ** 2).mean(axis=2) + 1e-12)
    db = 20 * np.log10(rms)
    top = db.max(axis=0)
    rel = db - top
    whole = 20 * np.log10(np.sqrt((sig ** 2).mean(axis=1)) + 1e-12)
    share = (sig ** 2).mean(axis=1)
    share = share / share.sum()
    cells = gates_sid[:, :sec]
    low = cells & (rel < -20)
    gl = np.array(PAN_CFG)
    L = (sig * gl[:, :1]).sum(axis=0); R = (sig * gl[:, 1:]).sum(axis=0)
    gh = np.array(PAN_HARD)
    Lh = (sig * gh[:, :1]).sum(axis=0); Rh = (sig * gh[:, 1:]).sum(axis=0)
    corr = lambda a, b: float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else float("nan")
    return dict(db=whole.tolist(), share=share.tolist(), gated_cells=int(cells.sum()), low_cells=int(low.sum()),
                lr_db=float(10 * np.log10(((L ** 2).mean() + 1e-12) / ((R ** 2).mean() + 1e-12))),
                corr=corr(L, R), corr_hard=corr(Lh, Rh),
                lr_db_hard=float(10 * np.log10(((Lh ** 2).mean() + 1e-12) / ((Rh ** 2).mean() + 1e-12))),
                mix_rms_db=float(20 * np.log10(np.sqrt(((L ** 2 + R ** 2) / 2).mean()) + 1e-12)),
                mix_peak=float(max(abs(L).max(), abs(R).max())), L=L, R=R)


def write_wav(path, sig, rate=48000):
    import wave
    peak = max(1e-9, float(np.abs(sig).max()))
    x = (sig / peak * 0.89 * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1 if x.ndim == 1 else 2)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes((x if x.ndim == 1 else np.ascontiguousarray(x.T)).tobytes())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["lines", "idiom", "levels", "filters", "registers"])
    ap.add_argument("image")
    ap.add_argument("master")
    ap.add_argument("--stems", default="")
    ap.add_argument("--json", default="")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args(argv)
    import yaml
    doc = yaml.safe_load(open(a.master))
    secs = sections(doc)
    spans = carol_spans(secs)
    if a.cmd == "idiom":
        res = idiom(doc)
    else:
        stream, n = read_stream(a.image)
        regs = decode(stream, n)
        if a.cmd == "registers":
            res = registers(regs, secs)
        elif a.cmd == "filters":
            res = filters(regs, spans)
        elif a.cmd == "lines":
            va = voice_arrays(regs)
            env = envelope(va)
            rows = analyse_lines(regs, va, env, spans)
            res = summarise_lines(rows, spans)
        else:
            res = levels(regs, spans, secs, a)
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, default=float))
    else:
        print(json.dumps(res, indent=1, default=float))


def filters(regs, spans):
    """Per SID over the whole cycle: volume nibble, share of frames with a routed voice and a filter mode,
    median cutoff register (11 bits) and resonance while filtering, share of frames with any voice gated."""
    out = []
    for s in range(10):
        b = s * 25
        vol = regs[:, b + 24] & 15
        route = regs[:, b + 23] & 7
        mode = (regs[:, b + 24] >> 4) & 7
        on = (route != 0) & (mode != 0)
        fc = (regs[:, b + 21] & 7).astype(int) | regs[:, b + 22].astype(int) << 3
        res = regs[:, b + 23] >> 4
        gated = np.zeros(len(regs), bool)
        for v in range(3):
            gated |= (regs[:, b + 7 * v + 4] & 1) != 0
        out.append(dict(sid=s + 1, vol_med=int(np.median(vol)), vol_min=int(vol.min()), vol_max=int(vol.max()),
                        gated=float(gated.mean()), filtered=float(on.mean()),
                        filtered_of_gated=float((on & gated).sum() / max(1, gated.sum())),
                        fc_med=int(np.median(fc[on])) if on.any() else 0,
                        fc_p10=int(np.percentile(fc[on], 10)) if on.any() else 0,
                        fc_p90=int(np.percentile(fc[on], 90)) if on.any() else 0,
                        res_med=int(np.median(res[on])) if on.any() else 0,
                        modes={m: float((mode[on] == m).mean()) for m in (1, 2, 4, 3, 5, 6, 7) if on.any()}))
    return out


def registers(regs, secs):
    """Per region: register writes per second by class, waveform shares of gated voice-frames, pitch range of
    gated pitched voice-frames (share per octave band), and the share of gated voice-frames whose pulse width,
    pitch or filter cutoff changes within the next 25 frames of the same note (movement)."""
    starts = []
    reg = -1
    for name, st, _ in secs:
        if reg + 1 < len(REGION_FIRST) and stem(name) == REGION_FIRST[reg + 1]:
            reg += 1
            starts.append(st)
    starts.append(len(regs))
    va = voice_arrays(regs)
    classes = {"freq": (0, 1), "pw": (2, 3), "ctrl": (4,), "adsr": (5, 6)}
    out = []
    for r in range(10):
        a, b = starts[r], starts[r + 1]
        d = regs[a + 1:b] != regs[a:b - 1]
        secs_r = (b - a) / FPS
        row = dict(region=r + 1, seconds=secs_r)
        for name, ofs in classes.items():
            tot = 0
            for s in range(10):
                for v in range(3):
                    for o in ofs:
                        tot += int(d[:, s * 25 + 7 * v + o].sum())
            row[name + "_per_s"] = tot / secs_r
        row["filter_per_s"] = sum(int(d[:, s * 25 + o].sum()) for s in range(10) for o in (21, 22, 23)) / secs_r
        gate = va["gate"][:, a:b] & (va["wave"][:, a:b] != 0)
        tot = max(1, gate.sum())
        w = va["wave"][:, a:b]
        for nm, bit in (("tri", 1), ("saw", 2), ("pulse", 4), ("noise", 8)):
            row["wave_" + nm] = float((gate & ((w & bit) != 0)).sum() / tot)
        m = va["midi"][:, a:b][gate & ((w & 8) == 0)]
        row["midi_p05"] = pct(m, 5); row["midi_p50"] = pct(m, 50)
        row["midi_p95"] = pct(m, 95)
        mov = {}
        for nm, offs in (("pw", (2, 3)), ("pitch", (0, 1))):
            hit = 0
            for v in range(30):
                bb = (v // 3) * 25 + 7 * (v % 3)
                ch = np.zeros(b - a, bool)
                for o in offs:
                    ch[1:] |= regs[a + 1:b, bb + o] != regs[a:b - 1, bb + o]
                cs = np.concatenate([[0], np.cumsum(ch)])
                n = b - a
                idx = np.arange(n)
                fut = cs[np.minimum(idx + 26, n)] - cs[idx + 1]
                hit += int((gate[v] & (fut > 0)).sum())
            mov[nm] = hit / tot
        row["move_pw"] = mov["pw"]; row["move_pitch"] = mov["pitch"]
        out.append(row)
    return out


STEM_EXCERPTS = {"Jingle Bells": ("e-jingle", 30), "Carol of the Bells": ("b-upper", 30),
                 "O Holy Night": ("hn-refrain2", 30), "Silent Night": ("r-silent2", 30)}


def levels(regs, spans, secs, a):
    from multiprocessing import Pool
    va = voice_arrays(regs)
    env = envelope(va)
    snd = (env >= 0.1) & (va["wave"] != 0) & (va["vol"][np.arange(30) // 3] > 0)
    sec_start = {}
    for s in secs:
        sec_start.setdefault(stem(s[0]), s[1])
    jobs, meta = [], []
    for k, (region, label, sp) in enumerate(spans):
        a0, b0 = max(sp, key=lambda x: x[1] - x[0])
        if label in STEM_EXCERPTS:
            f0, seconds = sec_start[STEM_EXCERPTS[label][0]], STEM_EXCERPTS[label][1]
        else:
            seconds = min(20, int((b0 - a0) / FPS) - 1)
            f0 = a0 + max(0, (b0 - a0) // 2 - int(seconds * FPS) // 2)
        jobs.append((label, f0, seconds, regs))
        meta.append((region, label, f0, seconds))
    with Pool(a.workers) as p:
        done = p.map(render_excerpt, jobs, chunksize=1)
    res = []
    for (region, label, f0, seconds), (_, sig) in zip(meta, done):
        nfr = int(seconds * FPS)
        sec = sig.shape[1] // 48000
        g = np.zeros((10, sec), bool)
        for s in range(10):
            x = snd[3 * s:3 * s + 3, f0:f0 + nfr].any(axis=0)
            for t in range(sec):
                g[s, t] = x[int(t * FPS):int((t + 1) * FPS)].any()
        st = level_stats(sig, g)
        reg_slice = regs[f0:f0 + nfr]
        vol = [int(np.median(reg_slice[:, s * 25 + 24] & 15)) for s in range(10)]
        route = [int(np.bincount(reg_slice[:, s * 25 + 23] & 7).argmax()) for s in range(10)]
        mode = [int(np.bincount((reg_slice[:, s * 25 + 24] >> 4) & 7).argmax()) for s in range(10)]
        fc = [int(np.median((reg_slice[:, s * 25 + 21] & 7) | (reg_slice[:, s * 25 + 22].astype(int) << 3)))
              for s in range(10)]
        res.append(dict(region=region, carol=label, start_s=f0 / FPS, seconds=seconds, vol=vol, route=route,
                        mode=mode, fc=fc, **{k: v for k, v in st.items() if k not in ("L", "R")}))
        if a.stems and label in STEM_EXCERPTS:
            out = Path(a.stems)
            out.mkdir(parents=True, exist_ok=True)
            tag = f"r{region:02d}-" + re.sub(r"\W+", "-", label.lower())
            for s in range(10):
                write_wav(out / f"{tag}-sid{s + 1:02d}.wav", sig[s])
            wav = np.stack([st["L"], st["R"]])
            write_wav(out / f"{tag}-mix.wav", wav)
    return res


if __name__ == "__main__":
    main()
