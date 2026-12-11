"""SID idiom helpers for the 1.0.2 arrangements ("the C64 sound multiplied", docs/briefs/release-1.0.2.md).

Each helper returns a note string for Block.line. They encode techniques of 1980s SID music that the 1.0.1 score
lacked (docs/reviews/multisid-1.0.1.md): a broken chord on one gate (the wavetable plays it, the filter closes over
it), written swing, an articulate bass with octave jumps and chromatic approach notes, off-beat chord stabs as fast
arpeggios, drum programs written as notes.
"""
from fractions import Fraction as F

from kit import voiced, arp_token, bass_of, parse_chord, progression, name, midi, INSTRUMENTS

# Broken-chord shapes by chord length in steps: -1 is the chord's bass an octave below the voicing (C2-B2 + 12k).
HARP_SHAPES = {1: (1,), 2: (-1, 2), 3: (-1, 1, 2), 4: (-1, 0, 1, 2), 6: (-1, 0, 1, 2, 1, 0), 8: (-1, 0, 1, 2, 3, 2, 1, 0)}


def harp(prog, step, fpb, lo="Ab3", hi="F4", n=3, key=None, inst=None, bass_oct=0, shapes=None, avoid=None):
    """One gate per chord; the wavetable steps through the chord, one tone every `step` beats (`fpb` frames per
    beat), so one SID voice plays the bass note and the broken chord while the instrument's filter table closes over
    the gate, like a plucked string. In a slowed (rubato) bar the table runs on in frames and loops its shape."""
    shapes = shapes or HARP_SHAPES
    if True:
        out = []
        for sym, beats, notes in voiced(prog, n, lo, hi, key=key, avoid=avoid):
            if notes is None:
                out.append(f"r:{beats}")
                continue
            k = int(F(beats) / F(step))
            shape = shapes.get(k) or shapes[max(s for s in shapes if s <= k)]
            seq = []
            for i in shape:
                seq.append(bass_of(sym, 36) + 12 * (i + 1 + bass_oct) if i < 0 else notes[i % len(notes)])
            speed = int(F(step) * fpb)
            out.append(f"{arp_token(0, [m - 48 for m in seq], speed)}{'@' + inst if inst else ''}:{beats}")
        return " ".join(out)


def swing(line, ratio=F(4, 7), beat=F(1)):
    """Written swing as a time warp: inside every `beat`, the first half is stretched to `ratio` of the beat and the
    second half squeezed into the rest, so off-beat eighths (and the sixteenths around them) arrive late. At 28
    frames per beat and ratio 4/7 the eighths are 16 + 12 frames and every sixteenth position stays on a frame."""
    ratio, beat = F(ratio), F(beat)

    def w(t):
        k, f = divmod(F(t), beat)
        f = f / beat
        g = f * 2 * ratio if f <= F(1, 2) else ratio + (f - F(1, 2)) * 2 * (1 - ratio)
        return (k + g) * beat
    out, pos = [], F(0)
    for tok in line.split():
        if ":" not in tok:            # slur marks "(" and ")"
            out.append(tok)
            continue
        n, d = tok.rsplit(":", 1)
        a, e = w(pos), w(pos + F(d))
        pos += F(d)
        out.append(f"{n}:{e - a}")
    return " ".join(out)


def walking(prog, lo=36, inst=None, accent_inst=None, octave_jump=True, approach=True, unit=F(1, 2),
            pattern=("R", "8", "5", "R")):
    """An articulate bass: per chord the steps of `pattern` (R root or slash bass, 8 octave, 5 fifth, 3 third, 6 sixth,
    b7 seventh, - rest, ~ hold) every `unit` beats; the last step of a chord becomes a chromatic or diatonic approach
    to the next chord's bass when `approach`. `accent_inst` plays the first note of every chord (a drum attack)."""
    items = progression(prog)
    out = []
    for k, (sym, d) in enumerate(items):
        if sym == "r":
            out.append(f"r:{d}")
            continue
        root, ivs, _ = parse_chord(sym)
        b = bass_of(sym, lo)
        pcs = {(root + i) % 12 for i in ivs}
        third = b + ((root + (3 if (root + 3) % 12 in pcs else 4) - b) % 12 or 12)
        fifth = b + ((root + 7 - b) % 12 or 12)
        sixth = b + ((root + 9 - b) % 12 or 12)
        sev = b + ((root + (10 if (root + 10) % 12 in pcs else 11) - b) % 12 or 12)
        steps = {"R": b, "8": b + 12, "5": fifth, "5-": fifth - 12, "3": third, "6": sixth, "b7": sev}
        n = int(F(d) / F(unit))
        notes = []
        for j in range(n):
            s = pattern[j % len(pattern)]
            if s == "~" and notes:
                notes[-1][1] += F(unit)
            elif s in ("-", "~"):
                notes.append(["r", F(unit)])
            else:
                notes.append([steps[s], F(unit)])
        rem = F(d) - n * F(unit)
        if rem and notes:
            notes[-1][1] += rem
        elif rem:
            notes.append([b, rem])
        if approach and k + 1 < len(items) and items[k + 1][0] != "r" and len(notes) >= 2 and notes[-1][0] != "r":
            nxt = bass_of(items[k + 1][0], lo)
            cur = notes[-2][0] if notes[-2][0] != "r" else b
            if nxt != b:
                # approach from a semitone on the side we come from (above when falling, below when rising)
                notes[-1][0] = nxt + (1 if cur > nxt else -1)
        for j, (m, dd) in enumerate(notes):
            if m == "r":
                out.append(f"r:{dd}")
            else:
                tag = accent_inst if (j == 0 and accent_inst) else inst
                out.append(f"{name(m)}{'@' + tag if tag else ''}:{dd}")
    return " ".join(out)


def stabs(prog, at, lo, hi, n=3, speed=2, length=F(1, 4), key=None, inst=None, bar=4, grid=F(1, 4), avoid=None):
    """Chord stabs as fast one-gate arpeggios at the positions `at` (beats in a bar of `bar` beats); the classic SID
    off-beat comp. A chord change cuts a stab short."""
    on = {F(x) for x in at}
    out, pos = [], F(0)
    for sym, d, notes in voiced(prog, n, lo, hi, key=key, avoid=avoid):
        end = pos + F(d)
        t = pos
        while t < end:
            if notes is not None and (t % bar) in on:
                ln = min(F(length), end - t)
                out.append(f"{arp_token(0, [m - 48 for m in notes], speed)}{'@' + inst if inst else ''}:{ln}")
                t += ln
            else:
                st = min(F(grid), end - t)
                if out and out[-1].startswith("r:"):
                    out[-1] = f"r:{F(out[-1][2:]) + st}"
                else:
                    out.append(f"r:{st}")
                t += st
        pos = end
    return " ".join(out)


def chord_arp(prog, lo, hi, n=3, speed=1, key=None, inst=None, shape=None, avoid=None, drop_root=True):
    """A held chord as one arpeggio per chord (`speed` frames per tone): 1 frame is a single bright tone colour, 2-3
    a shimmer; `shape` reorders the voiced tones (indices)."""
    out = []
    for sym, d, notes in voiced(prog, n, lo, hi, key=key, avoid=avoid, drop_root=drop_root):
        if notes is None:
            out.append(f"r:{d}")
            continue
        seq = [notes[i % len(notes)] for i in shape] if shape else list(notes)
        out.append(f"{arp_token(0, [m - 48 for m in seq], speed)}{'@' + inst if inst else ''}:{d}")
    return " ".join(out)


def tag(line, inst):
    """Name an instrument on every note of a line that has none."""
    out = []
    for t in line.split():
        if ":" not in t:              # slur marks "(" and ")"
            out.append(t)
            continue
        n, d = t.rsplit(":", 1)
        out.append(t if n in ("r", "~") or "@" in n else f"{n}@{inst}:{d}")
    return " ".join(out)


def beats(line):
    return sum(F(t.rsplit(":", 1)[1]) for t in line.split())


__all__ = ["harp", "swing", "walking", "stabs", "chord_arp", "tag", "beats", "midi", "name"]


def slur(line, inst=None):
    """Slurs as SID legato: inside a "( ... )" group every note after the first is played by the legato twin of its
    instrument (same sound, gate held, no hard restart), so the pitch changes without a new attack ("Si-i-lent").
    The twin "<inst>_lg" is registered on first use. Block.line drops the paren marks, so they are resolved here."""
    out, depth, first = [], 0, False
    for t in line.split():
        if t == "(":
            depth, first = depth + 1, True
            continue
        if t == ")":
            depth = max(0, depth - 1)
            continue
        if ":" not in t:
            out.append(t)
            continue
        n, d = t.rsplit(":", 1)
        base, _, own = n.partition("@")
        if base in ("r", "~", "-"):
            out.append(t)
            continue
        ins = own or inst
        if depth and not first and ins:
            twin = ins + "_lg"
            if twin not in INSTRUMENTS:
                tw = dict(INSTRUMENTS[ins])
                tw["legato"] = True
                tw["hard_restart"] = {"frames": 0}
                INSTRUMENTS[twin] = tw
            n = f"{base}@{twin}"
        elif ins and not own:
            n = f"{base}@{ins}"
        first = False
        out.append(f"{n}:{d}")
    return " ".join(out)
