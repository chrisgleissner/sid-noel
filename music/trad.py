"""Accompaniment patterns for the traditional arrangements (revision 5, docs/briefs/recompose-traditional.md).

Every helper returns a note string for Block.line. Chords come from kit progressions ("C:2 G7/B:1 ..."). The tune
is always written out by the region; these helpers only make the accompaniment: a bass, broken chords, after-beat
chords (waltz, march, polka), a chorale, a drum part.
"""
from fractions import Fraction as F

from kit import progression, voiced, bass_of, name, arp_token, midi, parse_chord


def _items(prog):
    return progression(prog)


def bass_pattern(prog, lo=36, pattern=("R",), unit=1, inst=None):
    """A bass part: per chord, the steps of `pattern` every `unit` beats. Steps: "R" root (slash bass if given),
    "5" fifth above, "5-" fifth below, "8" octave above, "3" third, "-" rest, "~" hold the previous step.
    lo: the lowest MIDI note the root may take."""
    tag = f"@{inst}" if inst else ""
    out = []
    unit = F(unit)
    for sym, d in _items(prog):
        if sym == "r":
            out.append(f"r:{d}")
            continue
        root, ivs, _ = parse_chord(sym)
        b = bass_of(sym, lo)
        third = 3 if 3 in [i % 12 for i in ivs] else 4
        fifth = b + ((root + 7 - b) % 12 or 12)          # the chord's fifth (not the slash bass's) above the bass
        steps = {"R": b, "5": fifth, "5-": fifth - 12, "8": b + 12, "3": b + ((root + third - b) % 12 or 12)}
        n = int(F(d) / unit)
        rem = F(d) - n * unit
        cur = None
        notes = []
        for k in range(n):
            s = pattern[k % len(pattern)]
            if s == "~" and notes:
                notes[-1][1] += unit
                continue
            if s in ("-", "~"):
                notes.append(["r", unit])
                continue
            cur = steps[s]
            notes.append([name(cur), unit])
        if rem:
            if notes:
                notes[-1][1] += rem
            else:
                notes.append([name(b), rem])
        for n_, dd in notes:
            out.append(f"{n_}{tag if n_ != 'r' else ''}:{dd}")
    return " ".join(out)


def broken(prog, pattern, lo, hi, unit=F(1, 2), n=3, key=None, inst=None, drop_root=False, avoid=None):
    """Broken chords as separate notes (harp, guitar, piano): per chord, `pattern` indices into the voiced chord
    (0 = lowest), one note every `unit` beats, each held until the next."""
    tag = f"@{inst}" if inst else ""
    unit = F(unit)
    out = []
    for sym, d, notes in voiced(prog, n, lo, hi, key=key, drop_root=drop_root, avoid=avoid):
        if notes is None:
            out.append(f"r:{d}")
            continue
        k = int(F(d) / unit)
        rem = F(d) - k * unit
        seq = [notes[pattern[j % len(pattern)] % len(notes)] for j in range(k)]
        for j, m in enumerate(seq):
            dd = unit + (rem if j == len(seq) - 1 else 0)
            out.append(f"{name(m)}{tag}:{dd}")
        if not seq:
            out.append(f"r:{d}")
    return " ".join(out)


def afterbeats(prog, beats_on, lo, hi, n=3, speed=2, length=F(1, 2), key=None, inst=None, bar=3, avoid=None,
               grid=F(1, 2)):
    """After-beat chords (waltz "pah-pah", march and polka off-beats): the chord as one short strum (an arpeggio
    at `speed` frames per step) at each position in `beats_on` (beats inside a bar of `bar` beats), `length` long.
    Positions run on in time across chords; a chord change cuts a strum short."""
    tag = f"@{inst}" if inst else ""
    on = {F(x) for x in beats_on}
    out = []
    pos = F(0)
    for sym, d, notes in voiced(prog, n, lo, hi, key=key, avoid=avoid):
        end = pos + F(d)
        t = pos
        while t < end:
            if notes is not None and (t % bar) in on:
                ln = min(F(length), end - t)
                out.append(f"{arp_token(0, [m - 48 for m in notes], speed)}{tag}:{ln}")
                t += ln
            else:
                step = min(F(grid), end - t)
                out.append(f"r:{step}")
                t += step
        pos = end
    return _merge_rests(" ".join(out))


def chorale(prog, parts, lo, hi, key=None, inst=None, rhythm=None, avoid=None):
    """`parts` held chord voices (low to high), voice-led, re-struck on `rhythm` (durations per chord)."""
    from kit import inner_voices
    return inner_voices(prog, parts, lo, hi, key=key, inst=inst, rhythm=rhythm) if avoid is None else \
        inner_voices(prog, parts, lo, hi, against=avoid, key=key, inst=inst, rhythm=rhythm)


def drums(pattern, total, note="C3", unit=F(1, 4), inst=None):
    """A drum part from a pattern string (x stroke, . rest; one character per `unit` beats), repeated to `total`."""
    tag = f"@{inst}" if inst else ""
    unit = F(unit)
    one = [(c == "x") for c in pattern]
    out, t, k = [], F(0), 0
    while t < total:
        d = min(unit, F(total) - t)
        out.append(f"{note}{tag}:{d}" if one[k % len(one)] else f"r:{d}")
        t += d
        k += 1
    return _merge_rests(" ".join(out))


def _merge_rests(line):
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        if n == "r" and out and out[-1][0] == "r":
            out[-1][1] += F(d)
        else:
            out.append([n, F(d)])
    return " ".join(f"{n}:{d}" for n, d in out)


def echo_line(line, beats, total=None, k=0):
    """A delayed copy of a line (an echo written as a part), cut to the original length."""
    from kit import delayed
    return delayed(line, beats, k, total)


def staccato(line, keep=F(3, 4)):
    """Shorten every note to `keep` of its length (the rest follows): detached articulation for a tune."""
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        d = F(d)
        if n in ("r", "~"):
            out.append(tok)
            continue
        a = d * F(keep)
        a = max(F(1, 4), (a * 4).__floor__() / F(4)) if d > F(1, 4) else d
        out.append(f"{n}:{a}")
        if d - a > 0:
            out.append(f"r:{d - a}")
    return " ".join(out)


__all__ = ["bass_pattern", "broken", "afterbeats", "chorale", "drums", "echo_line", "staccato", "midi", "name"]
