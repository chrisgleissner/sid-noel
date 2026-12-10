"""Expressive arranging layer on top of tools/arrange.py.

Parts are composed as continuous lines over a whole piece (blocks of bars with one meter each), then:
- chord onsets on the keyboard voices are rolled (each higher voice a few video frames later),
- melodic voices get small, seeded micro-delays (never earlier than the grid, so bars stay aligned),
- every block is cut into short timeline sections whose per-voice levels follow dynamic curves,
  which turns SIDWave's per-attack sustain scaling into phrase-level crescendo and diminuendo.

All times are Fractions of a beat. One video frame is 1/FPB beat.
"""
from fractions import Fraction as F
import os
import random
import re

from arrange import parse_line, voice_progression, progression, apply_rhythm, midi, name, grid_tempo

NOTE = re.compile(r"^(/?[A-G][#b]?-?\d!?(@\w+)?|ARP:[\d.:-]+(@\w+)?)$")


def is_note(tok):
    return bool(NOTE.match(tok))


def to_abs(events):
    """(token, dur) list -> [(start, dur, token)] for notes only, plus the total length. Ties extend notes."""
    out, pos = [], F(0)
    for tok, d in events:
        if tok in ("(", ")", "|"):
            continue
        if tok == "~" and out and out[-1][0] + out[-1][1] == pos:
            s, dd, t = out[-1]
            out[-1] = (s, dd + d, t)
        elif is_note(tok):
            out.append((pos, d, tok))
        pos += d
    return out, pos


def from_abs(notes, total, slurs=None):
    """[(start, dur, token)] -> (token, dur) list with rests between notes; notes are clipped to the next onset."""
    notes = sorted(notes)
    ev, pos = [], F(0)
    for i, (s, d, t) in enumerate(notes):
        end = min(s + d, notes[i + 1][0] if i + 1 < len(notes) else total, total)
        if s >= total or end <= s:
            continue
        if s > pos:
            ev.append(("r", s - pos))
        ev.append((t, end - s))
        pos = end
    if pos < total:
        ev.append(("r", total - pos))
    return ev


def delay_onsets(events, delays, legato=True):
    """Shift note onsets later by delays[i] (beats). With legato the previous note is extended to the new onset."""
    notes, total = to_abs(events)
    out = []
    for i, (s, d, t) in enumerate(notes):
        dl = delays[i] if i < len(delays) else F(0)
        if s + dl >= s + d:  # never delay past the note's own end
            dl = F(0)
        out.append([s + dl, d - dl, t])
    if legato:
        for i in range(len(out) - 1):
            s, d, t = out[i]
            orig_end = notes[i][0] + notes[i][1]
            if orig_end == notes[i + 1][0]:  # the notes were contiguous: keep them contiguous
                out[i][1] = out[i + 1][0] - s
    return from_abs([tuple(x) for x in out], total)


class Piece:
    """A piece of consecutive blocks. Each block has a meter, a bar count and lines per role."""

    def __init__(self, fpb, seed=1):
        self.fpb = fpb
        self.frame = F(1, fpb)
        self.blocks = []
        self.rng = random.Random(seed)
        # Frame-level timing inside the score needs 1-frame groove entries, which the SIDWave player does not
        # survive in long windows; rolls and laid-back timing are applied by tools/render_stream.mjs --voice-delay.
        self.fine = False

    def block(self, name, bars, meter=4, seg=2, fpb=None):
        """A block of bars in one meter. `fpb` (frames per beat, a multiple of 4) gives the block its own grid
        tempo; by default the piece's."""
        b = Block(self, name, bars, meter, seg, fpb)
        self.blocks.append(b)
        return b

    def humanize(self, events, max_frames=1, accent_late=0):
        """Random 0..max_frames delays per note; notes marked by accent_late get extra lateness (rubato peaks)."""
        if not self.fine:
            return list(events)
        notes, _ = to_abs(events)
        delays = [self.frame * self.rng.randint(0, max_frames) for _ in notes]
        return delay_onsets(events, delays)

    def emit(self, score):
        for b in self.blocks:
            b.emit(score)


class Block:
    def __init__(self, piece, name, bars, meter, seg, fpb=None):
        self.piece, self.name, self.bars, self.meter, self.seg = piece, name, bars, meter, seg
        self.fpb = fpb or piece.fpb
        if self.fpb % 4:
            raise ValueError(f"block {name}: {self.fpb} frames per beat is not a whole number of frames per sixteenth")
        self.lines = {}      # role -> events
        self.fx = {}         # role -> pattern fx
        self.curves = {}     # role -> [(bar, level)] breakpoints, level 1-15
        self.fcurves = {}    # sid id -> [(bar, cutoff offset)] breakpoints
        self.section_opts = {}
        self.bar_fpb = {}    # bar index -> frames per beat for that bar (ritardando, push)
        self.section_log = []   # (section name, first bar, bars) of the sections emit() made; music/digi.py places hits in them

    def tempo(self, *bars_fpb):
        """Per-bar tempo changes: tempo((7, 44), (8, 48)) slows bars 7 and 8 (0-based) to 44 and 48 frames per beat.
        Each value is a multiple of 4. A ritardando at a phrase end, a push into a chorus."""
        for bar, fpb in bars_fpb:
            if fpb % 4:
                raise ValueError(f"block {self.name}: {fpb} frames per beat is not a multiple of 4")
            self.bar_fpb[bar] = fpb
        return self

    def fpb_at(self, bar):
        return self.bar_fpb.get(bar, self.fpb)

    @property
    def frames(self):
        """Length of the block in frames, per-bar tempo changes included."""
        return sum(self.bar_beats * self.fpb_at(k) for k in range(self.bars))

    @property
    def bar_beats(self):
        m = self.meter
        if isinstance(m, int):
            return F(m)
        n, d = str(m).split("/")
        return F(int(n) * 4, int(d))

    @property
    def beats(self):
        return self.bar_beats * self.bars

    def line(self, role, text_or_events, unit=F(1), inst=None, fx=None, human=0):
        ev = parse_line(text_or_events, unit) if isinstance(text_or_events, str) else list(text_or_events)
        ev = [e for e in ev if e[0] != "|"]
        if inst:
            ev = [(t + "@" + inst if is_note(t) and "@" not in t else t, d) for t, d in ev]
        total = sum(d for _, d in ev)
        if total != self.beats:
            raise ValueError(f"block {self.name} role {role}: {total} beats, block needs {self.beats}")
        if human:
            ev = self.piece.humanize(ev, human)
        self.lines[role] = self._fit(ev)
        if fx:
            self.fx[role] = fx
        return self

    def _fit(self, ev):
        """Keep every note, rest and section-crossing tie fragment at least 3 frames long, so the SIDWave hard
        restart (2 frames before an attack) always fits: onsets just after a section boundary move onto it, notes
        that would spill 1-2 frames into the next section end at the boundary, short rests are absorbed."""
        fr = F(1, self.fpb)
        m = 3 * fr
        segb = self.bar_beats * self.seg
        notes, total = to_abs(ev)
        fixed = []
        for s, d, t in notes:
            e = s + d
            off = s % segb
            if 0 < off < m:
                s = s - off
            eoff = e % segb
            if 0 < eoff < m and e - eoff > s:
                e = e - eoff
            fixed.append([s, e, t])
        fixed.sort()
        for i in range(len(fixed) - 1):  # absorb short gaps into the previous note
            if 0 < fixed[i + 1][0] - fixed[i][1] < m:
                fixed[i][1] = fixed[i + 1][0]
        if fixed and 0 < fixed[0][0] < m:
            fixed[0][0] = F(0)
        out = from_abs([(s, e - s, t) for s, e, t in fixed if e - s >= m], total)
        # a trailing rest shorter than m at the end of the block: extend the previous note
        if len(out) >= 2 and out[-1][0] == "r" and out[-1][1] < m and is_note(out[-2][0]):
            out[-2] = (out[-2][0], out[-2][1] + out[-1][1])
            out.pop()
        return out

    def dyn(self, role_or_roles, *points):
        """Dynamic curve: dyn("lead", (0, 8), (4, 11), (8, 7)) = level 8 at bar 0, 11 at bar 4, 7 at bar 8."""
        roles = [role_or_roles] if isinstance(role_or_roles, str) else role_or_roles
        for r in roles:
            self.curves[r] = list(points)
        return self

    def fcurve(self, sid, *points):
        """Filter cutoff offset curve for one SID ("sid8"), register units, like dyn()."""
        self.fcurves[sid] = list(points)
        return self

    def level_at(self, role, bar, curves=None):
        pts = (curves or self.curves).get(role)
        if not pts:
            return None
        if bar <= pts[0][0]:
            return pts[0][1]
        for (b0, l0), (b1, l1) in zip(pts, pts[1:]):
            if b0 <= bar <= b1:
                return l0 + (l1 - l0) * (bar - b0) / (b1 - b0)
        return pts[-1][1]

    def _legato_clamp(self, score, role, vid, lo, hi, a, b, chain):
        """A legato instrument holds its gate across notes, and the SID envelope only decays toward the sustain
        level: a sustain that rises under a held gate sends the envelope to zero and the voice goes silent. Inside a
        chain of joined notes the level may therefore only fall: it is clamped to the level of the chain so far, and a
        ramp inside the section never rises. A higher level takes effect at the next gate-on after a rest."""
        cut = slice_events(self.lines.get(role, []), lo, hi) if role in self.lines else []
        notes = [t for t, _ in cut if t not in ("r", "~")]
        default = score.voice_extra.get(vid, {}).get("instrument")
        legato = any(score.instruments.get((t.split("@", 1)[1] if "@" in t else default), {}).get("legato") for t in notes)
        if not legato:
            chain.pop(role, None)
            return a, b
        if cut and cut[0][0] != "r" and role in chain:
            a = min(a, chain[role])
        b = min(b, a)
        if cut and cut[-1][0] == "r":
            chain.pop(role, None)
        else:
            chain[role] = b
        return a, b

    def emit(self, score):
        bb = self.bar_beats
        start = 0
        k = 0
        chain = score.__dict__.setdefault("legato_chain", {})     # role -> sustain level of a gate held across sections
        while start < self.bars:
            n = min(self.seg, self.bars - start)
            # a section has one tempo: end it where the per-bar tempo changes
            for j in range(1, n):
                if self.fpb_at(start + j) != self.fpb_at(start):
                    n = j
                    break
            levels = {}
            for role in self.curves:
                a, b = self.level_at(role, start), self.level_at(role, start + n)
                vid = score.role_voice[role]
                a, b = max(1, round(a)), max(1, round(b))
                a, b = self._legato_clamp(score, role, vid, bb * start, bb * (start + n), a, b, chain)
                levels[f"v{vid}"] = a if a == b else {"from": a, "to": b}
            filt = {}
            for sid in self.fcurves:
                a, b = round(self.level_at(sid, start, self.fcurves)), round(self.level_at(sid, start + n, self.fcurves))
                # SIDWave player bug: a section cutoff ramp on SID 1 makes the player run away. SID 1 gets
                # the section's mean offset as a constant instead.
                if sid == "sid1" and not os.environ.get("SIDNOEL_SID1_RAMPS"):
                    a = b = round((a + b) / 2)
                filt[sid] = {"cutoff": a if a == b else {"from": a, "to": b}}
            fpb = self.fpb_at(start)
            tempo = None if fpb == self.piece.fpb else grid_tempo(fpb)
            sec = score.section(f"{self.name}-{k}", n, meter=self.meter, tempo=tempo, levels=levels or None,
                                filt=filt or None, **self.section_opts)
            self.section_log.append((f"{self.name}-{k}", start, n))
            lo, hi = bb * start, bb * (start + n)
            for role, ev in self.lines.items():
                cut = slice_events(ev, lo, hi)
                if all(t in ("r", "~") for t, _ in cut):
                    if all(t == "r" for t, _ in cut):
                        continue
                sec.part(role, cut, fx=self.fx.get(role))
            start += n
            k += 1


def slice_events(events, lo, hi):
    """Events between beat lo and hi; a note crossing lo continues as ties (no new attack)."""
    out, pos = [], F(0)
    for tok, d in events:
        s, e = pos, pos + d
        pos = e
        if e <= lo or s >= hi:
            continue
        a, b = max(s, lo), min(e, hi)
        if s < lo and tok not in ("r", "-"):
            out.append(("~", b - a))
        else:
            out.append((tok, b - a))
    # slur markers are dropped by to_abs-based processing; keep only timed tokens
    return [(t, d) for t, d in out if d > 0]


# ---------------------------------------------------------------------------------------------------------------------
# Keyboard: rolled voicings with rhythm cells

def sounding_per_chord(prog, lines):
    """For each chord of prog, the MIDI notes of the given lines that sound during it (to keep voicings clear)."""
    items = progression(prog)
    notes = []
    for ev in lines:
        ab, _ = to_abs(ev)
        notes += [(s, d, midi(re.sub(r"[/!]|@\w+", "", t))) for s, d, t in ab]
    out, pos = [], F(0)
    for sym, beats in items:
        out.append(sorted({m for s, d, m in notes if s < pos + beats and s + d > pos}))
        pos += beats
    return out


def rolled_keys(piece, prog, rhythms, n, lo, hi, start=None, roll=2, unit=F(1, 2), spread=1, avoid=None):
    """Voice a progression on n voices; rhythms is one rhythm string per chord ("x:3 x:1" in units, r = rest).

    Returns (lines per voice low->high, last voicing). Voice k's onsets are delayed by k*roll frames plus a
    random 0..spread frames on the whole chord, like a pianist's hand.
    """
    v = voice_progression(progression(prog), n, midi(lo), midi(hi), start=start, avoid=avoid)
    lines = [[] for _ in range(n)]
    rh_iter = iter(rhythms)
    for sym, beats, notes in v:
        if notes is None:
            for k in range(n):
                lines[k].append(("r", beats))
            continue
        rh = next(rh_iter)
        parts = apply_rhythm([(sym, beats, notes)], rh, unit)
        for k in range(n):
            lines[k] += parts[k]
    last = [x[2] for x in v if x[2] is not None]
    if not piece.fine:
        return lines, (last[-1] if last else start)
    out = []
    chord_jitter = None
    for k, ev in enumerate(lines):
        notes, _ = to_abs(ev)
        if chord_jitter is None:
            chord_jitter = [piece.rng.randint(0, spread) for _ in range(len(notes) + 64)]
        delays = [piece.frame * (k * roll + chord_jitter[i % len(chord_jitter)]) for i in range(len(notes))]
        out.append(delay_onsets(ev, delays))
    return out, (last[-1] if last else start)
