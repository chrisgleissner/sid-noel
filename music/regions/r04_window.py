"""Region 4: Window. A quiet piano bar: electric piano, walking upright bass, brushes, a vibraphone guest.
We Wish You a Merry Christmas (3/4, verse and "Good tidings" refrain) and Jolly Old Saint Nicholas (4/4), B-flat.

The piano trio plays inside; halfway through, carol singers pass outside the window ("Good tidings", four real
voices, no band). The pianist answers with a four-voice fugato on Jolly, the band swings it against Jingle Bells,
and for the last verse of We Wish the singers and the band join (all ten SIDs). Enters from Region 3's F dominant
and dissolves on Am7b5 -> D7b9, the dominant of G minor, where Region 5's ring bell already sounds.
See NOTES-r04.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, PADS, INSTRUMENTS, beats_of, octave, parse_chord, parse_line, sounding_per_chord  # noqa: F401

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (region-local)

# The electric piano's singing right hand, for the unfiltered SIDs 2, 3, 6 and 7: a one-frame triangle tine an
# octave up, then a triangle body with a soft sustain. The tine was a narrow pulse at attack 0, which on these
# unfiltered SIDs sounded like a loud, distorted chirp on every note; a triangle tine and an 8 ms attack keep the
# strike without the edge.
INSTRUMENTS["r04_tine"] = {
    "waveform": "triangle", "adsr": [1, 10, 4, 9],
    "wavetable": [{"wave": "tri", "note": "+12", "frames": 1}, {"wave": "tri"}],
}
# The far bell of Region 5, heard through the window in the last two bars: a triangle with the ring bit set, and
# its ring source on the voice before it (pluckR1), scored as short strikes an octave above (as in r05_bells).
INSTRUMENTS["r04_farbell"] = {
    "waveform": "triangle", "adsr": [0, 10, 0, 11],
    "wavetable": [{"wave": "tri", "ring": True, "note": "+12", "frames": 1}, {"wave": "tri", "ring": True}],
}
INSTRUMENTS["r04_strike"] = {"waveform": "triangle", "adsr": [0, 7, 0, 7]}
# Wind and snow outside the window: soft noise whose pitch (the noise clock) drifts from note to note (each note
# re-gated softly). Socket SID 10, optional. The renderer forces the filter registers of SIDs without a filter
# owner to zero, so the wind is shaped by pitch and level, not by a band-pass.
INSTRUMENTS["r04_wind"] = {"waveform": "noise", "adsr": [11, 0, 6, 11], "hard_restart": {"frames": 0}}

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in B-flat, quarter note = 1 beat.

# We Wish You a Merry Christmas (English traditional), checked against the lead sheet published by singing-bell.com
# (G major there; "Christmas, we" is three equal notes in bars 2 and 4). The pickup is one beat.
WISH_PICKUP = "F4:1"
WISH = ("Bb4:1 Bb4:0.5 C5:0.5 Bb4:0.5 A4:0.5 G4:1 G4:1 G4:1 C5:1 C5:0.5 D5:0.5 C5:0.5 Bb4:0.5 A4:1 A4:1 A4:1 "
        "D5:1 D5:0.5 Eb5:0.5 D5:0.5 C5:0.5 Bb4:1 G4:1 F4:0.5 F4:0.5 G4:1 C5:1 A4:1 Bb4:3")          # 8 bars
# Refrain, with its own pickup: "Good | tidings we | bring to | you and your | kin, good | tidings for |
# Christmas and a | happy new | year."
TIDINGS = ("F4:1 Bb4:1 Bb4:1 Bb4:1 A4:2 A4:1 Bb4:1 A4:1 G4:1 F4:2 F4:1 D5:1 C5:1 Bb4:1 F5:1 F4:1 F4:0.5 F4:0.5 "
           "G4:1 C5:1 A4:1 Bb4:3")                                                                   # 1 + 8 bars
# My four-part setting of the refrain for the singers outside (alto, tenor, bass under TIDINGS from its bar 1).
# Bar 6 turns E-flat major into E-flat minor under the repeated F (tenor G - G-flat - G).
TID_A = "F4:2 G4:1 F4:3 F4:2 D4:1 C4:3 D4:1 Eb4:1 F4:1 G4:1 C4:2 Eb4:3 D4:3"
TID_T = "D4:3 C4:2 D4:1 D4:2 Bb3:1 Bb3:2 A3:1 Bb3:3 G3:1 Gb3:2 G3:2 C4:1 Bb3:3"
TID_B = "Bb2:3 F2:2 D3:1 G2:2 Eb3:1 F2:3 Bb2:3 Eb3:3 C3:2 F2:1 Bb2:3"

# Jolly Old Saint Nicholas (American, 1860s), checked against the lead sheet published by singing-bell.com (F
# major, 2/4 there; values doubled here). Lines 2 and 4 start on the low sixth: "Don't you tell a single soul" is
# G G G G F F Bb, not a transposed copy of line 1. The printed anticipations ("-las", "way", "say") are kept.
JOLLY_L1 = "D5:1 D5:1 D5:1 D5:1 C5:1 C5:0.5 C5:2.5 Bb4:1 Bb4:1 Bb4:1 Bb4:0.5 D5:4.5"
JOLLY_L2 = "G4:1 G4:1 G4:1 G4:1 F4:1 F4:0.5 Bb4:2.5 F4:1 Bb4:1 C5:1 D5:0.5 C5:4.5"
JOLLY_L4 = "G4:1 G4:1 G4:1 G4:1 F4:1 F4:0.5 Bb4:2.5 C5:1 Bb4:1 C5:1 D5:0.5 Bb4:4.5"
JOLLY = " ".join([JOLLY_L1, JOLLY_L2, JOLLY_L1, JOLLY_L4])

# Jingle Bells chorus (Pierpont, 1857) in B-flat, first eight bars: the cycle's recurring answer, here the
# counter-melody to Jolly lines 1 and 2.
JB = ("D5:1 D5:1 D5:2 D5:1 D5:1 D5:2 D5:1 F5:1 Bb4:1.5 C5:0.5 D5:4 "
      "Eb5:1 Eb5:1 Eb5:1.5 Eb5:0.5 Eb5:1 D5:1 D5:1 D5:0.5 D5:0.5 D5:1 C5:1 C5:1 D5:1 C5:2 F5:2")

# Fugato on Jolly line 1 in diminution (eighths). Subject, real answer at the fifth, countersubject, and the
# subject in its original values (augmentation of the fugato subject) in the bass.
SUBJ = "D5:0.5 D5:0.5 D5:0.5 D5:0.5 C5:0.5 C5:0.5 C5:1 Bb4:0.5 Bb4:0.5 Bb4:0.5 Bb4:0.5 D5:2"
ANSW = "A4:0.5 A4:0.5 A4:0.5 A4:0.5 G4:0.5 G4:0.5 G4:1 F4:0.5 F4:0.5 F4:0.5 F4:0.5 A4:2"
CS_F = "F5:0.5 E5:0.5 F5:0.5 C5:0.5 Bb4:0.5 C5:0.5 D5:0.5 E5:0.5 F5:0.75 E5:0.25 D5:0.5 C5:0.5 Eb5:0.5 D5:0.5 C5:1"
CS_BB = "Bb4:0.5 A4:0.5 Bb4:0.5 F4:0.5 Eb4:0.5 F4:0.5 G4:0.5 A4:0.5 Bb4:0.75 A4:0.25 G4:0.5 F4:0.5 G4:0.5 A4:0.5 F4:1"
SUBJ_AUG = "D2:1 D2:1 D2:1 D2:1 C2:1 C2:1 C2:2 Bb1:1 Bb1:1 Bb1:1 Bb1:1 D2:4"

INTRO_PROG = "F13sus4:4 F7b9:4 Bbmaj9:4 Gm9:4 Cm9:4 F13:4"
WISH1_PROG = ("Bb69:3 G7/B:3 Cm9:3 F13:3 Bb9/D:3 Ebmaj9:3 Cm7:2 F7b9:1 Bb69:3 "
              "Gm9:3 Ebmaj9:3 Cm9:3 F13sus4:2 F7b9:1")
JOLLY1_PROG = ("Bbmaj9:4 F9sus4:2 F13:2 Gm9:4 Dm7:4 Ebmaj9:4 Bb69/D:4 Cm9:4 F13sus4:4 "
               "Bbmaj9:2 Dm7/A:2 Gm9:2 Gm7/F:2 Ebmaj9:2 Edim7:2 Bb69/F:2 G7b9:2 "
               "Cm9:4 F9sus4:2 Bb69/D:2 Ebmaj9:2 F13sus4:2 Ebm6:2 Bb69:2")
JOLLY2_PROG = ("Bbmaj9:4 F13sus4:4 Gm9:2 Ebmaj9:2 Bbmaj9/D:2 Bb13:2 Ebmaj9:4 F9:2 Bb69/D:2 Gm7:2 F13sus4:2 F13:4 "
               "Bbmaj9:2 Dm7/A:2 Gm9:2 Gm7/F:2 Ebmaj9:2 Ebm6:2 Bb69/D:2 G7b9:2 "
               "Em7b5:2 Ebmaj9:2 Dm7:2 Gm7:2 Cm9:2 F13sus4:2 Bb69:4")
# Last verse: starts on the relative minor, D7b9 under "Christmas, we", E-flat minor shadow, and under the held
# final B-flat the sky opens: G-flat major 7 (#11) -> E-flat minor 9 -> B-flat.
WISH3_PROG = ("Gm9:3 C9:3 F9sus4:3 D7b9:3 Gm7:3 Ebmaj9:2 Ebm6:1 Cm7:2 F7b9:1 Gbmaj7#11:3 Ebm9:3 Bb69:3 "
              "Gm9:3 F13:3")
OUTRO_PROG = "Bbmaj9:4 Gm9:4 Ebmaj9:4 Bb69/D:4 Cm9:4 Am7b5:4 D7b9:8"

BB_MAJOR = {10, 0, 2, 3, 5, 7, 9}


# ---------------------------------------------------------------------------------------------------------------------
# Local helpers

def place(total, *items):
    """A line of `total` beats with phrases at given beat positions: place(48, (12, "G4:3 F4:3"), (36, ...))."""
    out, pos = [], F(0)
    for start, line in sorted(items, key=lambda it: F(it[0])):
        start = F(start)
        if start < pos:
            raise ValueError(f"phrase at beat {start} overlaps the previous one (ends {pos})")
        if start > pos:
            out.append(f"r:{start - pos}")
        out.append(line)
        pos = start + beats_of(line)
    if pos > total:
        raise ValueError(f"line ends at beat {pos}, block has {total}")
    if pos < total:
        out.append(f"r:{total - pos}")
    return " ".join(out)


def _near(pc, target, lo, hi):
    return min((m for m in range(lo, hi + 1) if m % 12 == pc), key=lambda m: (abs(m - target), m))


# Comping rhythms per chord length (beats): the left hand holds, the right hand answers off the beat.
RIGHT = {
    F(4): ["r:1.5 x:2.5", "r:0.5 x:1.5 r:0.5 x:1.5", "r:2.5 x:1.5", "x:1.5 x:2.5"],
    F(2): ["r:0.5 x:1.5", "r:1 x:1", "x:1.5 r:0.5", "r:1.5 x:0.5"],
    F(3): ["r:1 x:1 x:1", "r:1 x:2", "r:1.5 x:1.5", "r:1 x:1 r:1"],
    F(8): ["r:1.5 x:5.5 r:1"],   # the last chord of the region: released before the bar line
}
st4 = {"L": [53, 58], "R": [62, 67], "k": 0}


def comp(b, prog, against=(), right=True, left=True):
    """Electric-piano comping in rootless voicings, written as two hands on two SIDs. Left hand (SID 1, keysL1 and
    keysL3): the guide tones, third and seventh (or sixth), held for the chord. Right hand (SID 5, keysR1 and
    keysR3): two colour tones (ninth, thirteenth, fifth, #11), on anticipated and off-beat rhythms that change
    from chord to chord. Every voice moves to the nearest tone of the next chord; a colour tone a semitone from a
    melody note sounding with the chord is replaced. The root is left to the bass."""
    items = progression(prog)
    avoid = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else [[] for _ in items]
    lines = {r: [] for r in ("keysL1", "keysL3", "keysR1", "keysR3")}
    for (sym, d), av in zip(items, avoid):
        if sym == "r":
            for ln in lines.values():
                ln.append(("r", d))
            continue
        root, ivs, _ = parse_chord(sym)
        pcs = [(root + i) % 12 for i in ivs]
        iv12 = [i % 12 for i in ivs]
        third = next((i for i in iv12 if i in (3, 4)), 5 if 5 in iv12 else 7)
        sev = next((i for i in iv12 if i in (10, 11)), 9 if 9 in iv12 else (6 if 6 in iv12 and 3 in iv12 else 7))
        if sev == third:
            sev = 0
        mel = {m % 12 for m in av}
        hits = lambda i: any(((root + i) - q) % 12 in (1, 11) for q in mel)  # noqa: E731
        if hits(sev):  # e.g. the major seventh under a melody on the root: play the sixth (or the fifth)
            sev = next((i for i in (9, 10, 7) if i in iv12 and not hits(i) and i != third), sev)
        guide = [(root + third) % 12, (root + sev) % 12]
        plain5 = 6 not in iv12 and 8 not in iv12
        cands = [i for i in (2, 9, 7, 6, 8, 1, 0, 5)
                 if (i in iv12 or i == 0 or (i == 7 and plain5)) and (root + i) % 12 not in guide]
        ok = [(root + i) % 12 for i in cands if not any(((root + i) - q) % 12 in (1, 11) for q in mel | set(guide))]
        ok = [p for p in ok if p in pcs or p == root or (plain5 and p == (root + 7) % 12)]
        while len(ok) < 2:
            ok.append(guide[len(ok) % 2])
        lh = sorted(_near(p, t, 50, 62) for p, t in zip(guide, st4["L"]))
        if lh[0] == lh[1]:
            lh[1] += 12
        rh = sorted(_near(p, t, 62, 76) for p, t in zip(ok[:2], st4["R"]))
        if rh[0] == rh[1]:
            rh[1] = _near(ok[1], rh[0] + 5, 63, 79)
            rh.sort()
        st4["L"], st4["R"] = lh, rh
        pats = RIGHT.get(d)
        pat = pats[st4["k"] % len(pats)] if pats else f"x:{d}"
        st4["k"] += 1
        for role, note in zip(("keysL1", "keysL3"), lh):
            lines[role].append((name(note), d) if left else ("r", d))
        for role, note in zip(("keysR1", "keysR3"), rh):
            for tok in pat.split():
                t, dur = tok.split(":")
                lines[role].append((name(note) if t == "x" and right else "r", F(dur)))
    for role, ln in lines.items():
        b.line(role, ln, inst="ep")


def walk(prog, feel="walk", to=None, against=(), start=0, switch=None):
    """Upright bass, deterministic. "walk": quarter notes (chord tone on 1, two chord tones inside, an approach
    to the next root on the last beat: a semitone or tone above or below it, chosen so that it is not a semitone
    from a chord tone or from a melody note sounding with the chord; else the chord's fifth). "two": half-note
    two-feel. "waltz": dotted halves, or half + approach, in 3/4. `to` is the chord that follows. The bass rests
    before beat `start`; `switch=(beat, feel)` changes the feel from that beat on."""
    items = [(s, d) for s, d in progression(prog)]
    avoid = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else [[] for _ in items]
    out, pos = [], F(0)
    for i, (sym, d) in enumerate(items):
        pos += d
        if sym == "r" or pos - d < start:
            out.append(("r", d))
            continue
        if switch and pos - d >= switch[0]:
            feel = switch[1]
        r = bass_of(sym, 31)
        root, ivs, bass_pc = parse_chord(sym)
        pcs = {(root + x) % 12 for x in ivs}
        nsym = next((s for s, _ in items[i + 1:] if s != "r"), to)
        n = bass_of(nsym, 31) if nsym else r
        if n - r > 6:
            n -= 12
        elif r - n > 6:
            n += 12
        above_bass = sorted({(pc - r) % 12 for pc in pcs | {root}} - {0})
        third = next((x for x in above_bass if 3 <= x <= 5), above_bass[0])
        fifth = next((x for x in above_bass if 6 <= x <= 9 and x != third), 7)
        busy = pcs | {m % 12 for m in avoid[i]}
        clash = lambda x: any((x - q) % 12 in (1, 11) for q in busy)  # noqa: E731
        order = (n - 1, n + 1, n - 2, n + 2) if i % 2 == 0 else (n + 1, n - 1, n + 2, n - 2)
        cands = [x for x in order if not clash(x) and x % 12 != r % 12] + [r + fifth, r + third]
        appr = cands[0] if n % 12 != r % 12 else r + fifth
        while appr < 29:
            appr += 12
        while appr > 46:
            appr -= 12
        if feel == "walk" and d == 4:
            inner = [r + third, r + fifth] if i % 2 == 0 else [r + fifth, r + third]
            inner = [x - 12 if x > 46 else x for x in inner]
            if appr == inner[1]:
                appr = next((x for x in cands if x != inner[1]), appr)
            out += [(name(r), F(1)), (name(inner[0]), F(1)), (name(inner[1]), F(1)), (name(appr), F(1))]
        elif feel == "walk" and d == 2:
            out += [(name(r), F(1)), (name(appr), F(1))]
        elif feel == "two" and d == 4:
            out += [(name(r), F(2)), (name(r + fifth if r + fifth <= 46 else r + fifth - 12), F(2))]
        elif feel == "waltz" and d == 3:
            out += [(name(r), F(2)), (name(appr), F(1))] if i % 2 else [(name(r), F(3))]
        else:
            out.append((name(r), d))
    return out


def brushes(bars, meter=4, start=0, rim=False):
    """Brushes for `bars` bars after `start` silent bars: a swish on the back beats; `rim` adds a soft rim click
    on the last beat of every second bar (returned as a second line)."""
    cell = "r:1 w:1 r:1 w:1" if meter == 4 else "r:1 w:1 r:1"
    alt = cell if meter == 4 else "r:1 w:1 w:1"
    sw = " ".join([f"r:{start * meter}"] * (1 if start else 0) + [cell if k % 2 == 0 else alt for k in range(bars)])
    rm = " ".join([f"r:{start * meter}"] * (1 if start else 0)
                  + [f"r:{meter}" if k % 2 == 0 else f"r:{meter - 1} t:1" for k in range(bars)])
    return (sw, rm) if rim else sw


def build():
    global b
    TINE = "r04_tine"
    # -----------------------------------------------------------------------------------------------------------------
    # w-intro, 6 x 4/4: the pianist alone, dry: no bass, no brushes, no pad, no echo. Region 3's dominant resolves;
    # the right hand muses on "We wish you a merry" off the beat and ends on the carol's pickup note.
    b = P.block("w-intro", 6)
    intro = ("r:1.5 C5:0.5 D5:0.5 Eb5:0.5 G5:1 F5:1.5 D5:0.5 A4:2 r:0.5 F4:0.5 Bb4:1 Bb4:0.5 C5:0.5 Bb4:0.5 A4:0.5 "
             "G4:2.5 r:1.5 r:0.5 G4:0.5 C5:1 C5:0.5 D5:0.5 C5:0.5 Bb4:0.5 A4:2 r:1 F4:1")
    b.line("pluckL1", intro, inst=TINE, human=1)
    comp(b, INTRO_PROG, against=[intro])
    b.fcurve("sid1", (0, 0), (6, 100)).fcurve("sid5", (0, 0), (6, 100))
    b.dyn(["keysL1", "keysL3"], (0, 6), (6, 8)).dyn(["keysR1", "keysR3"], (0, 5), (6, 7)).dyn("pluckL1", (0, 8), (6, 10))

    # -----------------------------------------------------------------------------------------------------------------
    # wish1, 12 x 3/4: We Wish as a jazz waltz. The piano has the tune over a chromatic bass (Bb - B - C), the
    # upright enters in bar 5 (two-feel), the brushes in bar 5; the vibraphone guest answers "and a happy new
    # year" in the four-bar tag.
    b = P.block("wish1", 12, meter="3/4", seg=2)
    tune = ("Bb4:1 Bb4:0.5 C5:0.5 Bb4:0.5 A4:0.5 G4:1 G4:1.5 G4:0.5 C5:1 C5:0.5 D5:0.5 C5:0.5 Bb4:0.5 "
            "A4:1 A4:1.5 A4:0.5 D5:1 D5:0.5 Eb5:0.5 D5:0.5 C5:0.5 Bb4:1 G4:1 F4:0.5 F4:0.5 G4:1 C5:1 A4:1 Bb4:3")
    mel = place(36, (0, tune), (33, "r:1 F4:0.5 A4:0.5 C5:0.5 Eb5:0.5"))
    vib = place(36, (26, "F5:0.5 F5:0.5 G5:1 C6:1 A5:1 Bb5:3"))
    b.line("pluckL1", mel, inst=TINE, human=1)
    b.line("vib", vib, human=1)
    comp(b, WISH1_PROG, against=[mel, vib])
    b.line("bass", walk(WISH1_PROG, "waltz", to="Bbmaj9", against=[mel, vib], start=12))
    b.line("percL", brushes(8, 3, start=4))
    b.fcurve("sid1", (0, 50), (12, 150)).fcurve("sid5", (0, 50), (12, 150))
    b.dyn("pluckL1", (0, 9), (6, 11), (8, 9), (12, 9)).dyn("bass", (4, 8), (12, 9)).dyn("percL", (4, 2), (12, 3))
    b.dyn(["keysL1", "keysL3"], (0, 7), (12, 8)).dyn(["keysR1", "keysR3"], (0, 6), (8, 8), (12, 7))

    # -----------------------------------------------------------------------------------------------------------------
    # jolly1, 16 x 4/4: Jolly Old Saint Nicholas as a ballad. Lines 1-2: the piano, the tune phrased behind and
    # ahead of the beat; the bass moves from two-feel to walking in bar 5. Line 3: the vibraphone an octave up,
    # the piano fills its long note. Line 4: the piano again, the vibraphone in contrary motion above it, and a
    # minor plagal close (Ebm6 -> Bb) with G-flat in the vibraphone.
    b = P.block("jolly1", 16)
    ep = place(64, (0, "D5:0.75 D5:0.25 D5:1 D5:0.5 C5:1.5 r:0.5 C5:0.5 C5:3 Bb4:1 Bb4:0.5 Bb4:1 Bb4:1 D5:4.5 "
                       "G4:1 G4:0.5 G4:1 G4:1 F4:1 F4:0.5 Bb4:2.5 r:0.5 F4:1 Bb4:1 C5:1 D5:0.5 C5:3.5"),
               (45, "F5:0.5 D5:0.5 B4:1 Ab4:1"),
               (48, "G4:1 G4:1 G4:0.5 G4:1.5 F4:1 F4:0.5 Bb4:2.5 C5:1 Bb4:1 C5:1 D5:0.5 Bb4:0.5 Bb4:3"))
    vib = place(64, (32, octave("D5:1 D5:1 D5:0.5 D5:1 C5:0.5 C5:1 C5:0.5 C5:2.5 Bb4:1 Bb4:1 Bb4:1 Bb4:0.5 D5:4.5", 1)),
                (50, "Eb5:1 D5:1 C5:2 D5:2 G5:2 Eb5:1 F5:1 Gb5:2 F5:2"))
    b.line("pluckL1", ep, inst=TINE, human=1)
    b.line("vib", vib, human=1)
    comp(b, JOLLY1_PROG, against=[ep, vib])
    b.line("bass", walk(JOLLY1_PROG, "two", to="Bb69", against=[ep, vib], switch=(16, "walk")))
    sw, rm = brushes(12, 4, start=4, rim=True)
    b.line("percL", sw)
    b.line("percR", rm)
    b.fcurve("sid1", (0, 100), (12, 200), (16, 100)).fcurve("sid5", (0, 100), (12, 200), (16, 100))
    b.dyn("pluckL1", (0, 9), (6, 11), (8, 9), (12, 10), (14, 11), (16, 9)).dyn("bass", (0, 8), (8, 10), (16, 9))
    b.dyn(["keysL1", "keysL3"], (0, 7), (12, 9), (16, 7)).dyn(["keysR1", "keysR3"], (0, 6), (12, 9), (16, 6))
    b.dyn("percL", (4, 2), (12, 4), (16, 2)).dyn("percR", (4, 2), (16, 3))

    # -----------------------------------------------------------------------------------------------------------------
    # wish2, 12 x 3/4: the band stops. Wind and snow at the window; carol singers pass outside with "Good tidings
    # we bring", four real voices far away and unaccompanied: soprano (left, with its echo), alto (right), tenor
    # (left), bass (centre strings). In bar 8 E-flat major darkens to E-flat minor under the repeated F. The
    # pianist answers alone.
    b = P.block("wish2", 12, meter="3/4", seg=2)
    sop = place(36, (5, TIDINGS))
    b.line("lead2", sop, human=1)
    b.line("brass", place(36, (6, TID_A)), human=1)
    b.line("wind", place(36, (6, TID_T)), human=1)
    b.line("padL1", place(36, (6, TID_B)), inst="strings")
    b.line("atmos", "A5:8 C6:6 G5:8 B5:8 r:6", inst="r04_wind")
    ans = place(36, (31, "F5:1 D5:1 C5:1.5 Bb4:0.5 A4:1"))
    b.line("pluckL1", ans, inst=TINE, human=1)
    comp(b, "r:30 Gm9:3 F13:3", against=[ans], right=False)
    b.fcurve("sid2", (0, -150), (8, 0), (12, 0)).fcurve("sid6", (0, -100), (8, 50), (12, 0))
    b.fcurve("sid8", (0, -200), (8, 0), (12, -100))
    b.dyn("lead2", (1, 4), (4, 5), (8, 6), (10, 4)).dyn("brass", (2, 3), (8, 5), (10, 3)).dyn("wind", (2, 3), (8, 5), (10, 3))
    b.dyn("padL1", (0, 5), (12, 5)).dyn("atmos", (0, 3), (10, 2)).dyn(["keysL1", "keysL3"], (10, 6), (12, 7))

    # -----------------------------------------------------------------------------------------------------------------
    # w-fugato, 10 x 4/4: the pianist's private Bach moment. A four-voice fugato on Jolly line 1 in eighths:
    # subject (right), answer at the fifth (left) against the countersubject, subject in the tenor against the
    # countersubject and a syncopated free voice, then the upright enters with the subject in its original
    # quarter-note values (augmentation) while the soprano restates the subject and the alto slips in line 2 of
    # the tune ("G G G G F F"). No comping, no pad; brushes only with the bass.
    b = P.block("w-fugato", 10)
    b.line("pluckR1", " ".join([SUBJ, CS_F, "r:0.5 F5:2 Eb5:1.5 D5:2 C5:1 D5:1", SUBJ,
                                "r:0.5 G5:1 F5:0.5 D5:1.5 C5:0.5 D5:1.5 C5:0.5 A4:2"]), inst=TINE, human=1)
    b.line("pluckL1", " ".join(["r:8", ANSW, CS_BB,
                                "F4:0.5 G4:0.5 A4:0.5 Bb4:0.5 A4:0.5 G4:0.5 F4:1 "
                                "G4:0.5 F4:0.5 Eb4:0.5 D4:0.5 F4:0.5 Eb4:0.5 G4:1",
                                "G4:0.5 G4:0.5 G4:0.5 G4:0.5 F4:0.5 F4:0.5 F4:1 Bb4:2 F4:2"]), inst=TINE, human=1)
    b.line("pluckL2", " ".join(["r:16", octave(SUBJ, -1), "Bb3:2 D4:2 G3:3 Bb3:1", "Eb4:2 D4:2 D4:2 C4:2"]),
           inst=TINE, human=1)
    b.line("bass", "r:24 " + SUBJ_AUG)
    b.line("percL", brushes(4, 4, start=6))
    b.dyn(["pluckR1", "pluckL1", "pluckL2"], (0, 9), (6, 10), (10, 9)).dyn("bass", (6, 10), (10, 11)).dyn("percL", (6, 2), (10, 3))

    # -----------------------------------------------------------------------------------------------------------------
    # jolly2, 16 x 4/4: the band swings. Lines 1-2 as a quodlibet: Jolly in the piano's right hand against the
    # Jingle Bells chorus on the vibraphone an octave above, over a walking bass. Line 3: a piano solo paraphrase,
    # the vibraphone rests, E-flat minor under the repeated B-flat. Line 4: the vibraphone asks, the piano answers.
    b = P.block("jolly2", 16)
    solo = ("D5:0.5 F5:0.5 D5:1 r:0.5 D5:0.5 Eb5:0.5 D5:0.5 C5:1.5 A4:0.5 C5:1 Bb4:0.5 A4:0.5 "
            "Bb4:1 r:0.5 Bb4:0.5 Bb4:1 C5:0.5 Bb4:0.5 D5:3")
    ep = place(64, (0, JOLLY_L1 + " " + JOLLY_L2[:-len(" C5:4.5")] + " C5:4"),
               (32, solo),
               (56, "C5:1 Bb4:1 C5:1 D5:0.5 Bb4:0.5 Bb4:3"))
    vib = place(64, (0, octave(JB, 1)), (48, "G4:1 G4:0.5 G4:1 G4:1.5 F4:1 F4:0.5 Bb4:2.5"))
    b.line("pluckL1", ep, inst=TINE, human=1)
    # the solo chorus in octaves across the stereo field (left hand side: the tune, right: the octave above)
    b.line("pluckR1", place(64, (32, octave(solo, 1))), inst=TINE, human=1)
    b.line("vib", vib, human=1)
    b.line("lead2", place(64, (63, WISH_PICKUP)))
    comp(b, JOLLY2_PROG, against=[ep, vib])
    b.line("bass", walk(JOLLY2_PROG, "walk", to="Gm9", against=[ep, vib]))
    sw, rm = brushes(16, 4, rim=True)
    b.line("percL", sw)
    b.line("percR", rm)
    b.fcurve("sid1", (0, 150), (12, 250), (16, 150)).fcurve("sid5", (0, 150), (12, 250), (16, 150))
    b.dyn("pluckL1", (0, 10), (8, 11), (12, 11), (16, 9)).dyn("bass", (0, 9), (12, 10), (16, 9))
    b.dyn(["keysL1", "keysL3"], (0, 8), (12, 9), (16, 8)).dyn(["keysR1", "keysR3"], (0, 7), (12, 9), (16, 7))
    b.dyn("percL", (0, 3), (12, 4), (16, 3)).dyn("percR", (0, 3), (16, 3)).dyn("lead2", (15, 8), (16, 8))

    # -----------------------------------------------------------------------------------------------------------------
    # wish3, 12 x 3/4: the door opens: singers and band together, all ten SIDs. The verse passes antiphonally
    # from the left choir (voice, reed) to the right (flugelhorn, vibraphone), then both sides with a descant
    # that climbs an octave on the lead (centre, with its left and right echoes), three string voices, the piano
    # comping in waltz time, bass and brushes. Under the held last note the harmony opens (G-flat maj7#11,
    # E-flat minor 9, B-flat) while the reed rises and the descant falls by a semitone into the major chord.
    b = P.block("wish3", 12, meter="3/4", seg=2)
    sop = place(36, (0, "Bb4:1 Bb4:0.5 C5:0.5 Bb4:0.5 A4:0.5 G4:1 G4:1"),
                (11, "A4:1 D5:1 D5:0.5 Eb5:0.5 D5:0.5 C5:0.5 Bb4:1 G4:1 F4:0.5 F4:0.5 G4:1 C5:1 A4:1 Bb4:9"))
    brs = place(36, (5, "G4:1 C5:1 C5:0.5 D5:0.5 C5:0.5 Bb4:0.5 A4:1 A4:1"),
                (12, "Bb3:2 D4:1 D4:2 C4:1 Eb4:3 Db4:3 Bb3:3 D4:3"))
    desc = place(36, (12, "F5:1 G5:1 A5:1 Bb5:3 D6:1 Eb6:1 F6:1 F6:3 Eb6:3 D6:3"))
    reed = place(36, (0, "D4:2 F4:1 E4:2"), (21, "F4:3 Gb4:3 G4:3"))
    vib = place(36, (6, "Eb5:3 D5:2"))   # appoggiatura resolves onto the D7
    tag = place(36, (32, "F5:0.5 F5:0.5 G5:1 C6:1 A5:1"))
    b.line("lead2", sop, human=1)
    b.line("brass", brs, human=1)
    b.line("lead", desc, human=1)
    b.line("wind", reed, human=1)
    b.line("vib", vib, human=1)
    b.line("pluckL1", tag, inst=TINE, human=1)
    b.line("padL1", "F3:3 E3:3 Eb3:3 F#3:3 F3:3 G3:2 Gb3:1 G3:2 A3:1 Bb3:9 F3:3 Eb3:3", inst="strings")
    b.line("padL2", "Bb3:3 Bb3:3 Bb3:3 C4:3 Bb3:3 Bb3:3 Bb3:2 C4:1 Db4:6 D4:3 Bb3:3 A3:3", inst="strings")
    b.line("padL3", "D4:3 D4:3 C4:3 D4:3 D4:3 D4:2 C4:1 Eb4:3 r:9 D4:3 D4:3", inst="strings")
    comp(b, WISH3_PROG, against=[sop, brs, desc, reed, tag])
    b.line("bass", "G1:3 C2:2 E2:1 F2:3 D2:2 F#2:1 G2:2 D2:1 Eb2:3 C2:2 F2:1 Gb2:3 Eb2:3 Bb1:3 G1:2 A1:1 F2:3")
    b.line("percL", brushes(12, 3))
    b.fcurve("sid8", (0, -50), (7, 250), (8, 400), (10, 300), (12, 0)).fcurve("sid2", (0, 0), (8, 200), (12, 0))
    b.fcurve("sid6", (0, 0), (8, 250), (12, 0)).fcurve("sid1", (0, 150), (8, 300), (12, 150))
    b.fcurve("sid5", (0, 150), (8, 300), (12, 150))
    b.dyn("lead2", (0, 10), (4, 11), (8, 14), (10, 11)).dyn("brass", (1, 10), (4, 11), (8, 13), (10, 10))
    b.dyn("lead", (4, 9), (7, 12), (9, 12), (10, 10)).dyn("wind", (0, 9), (7, 10), (10, 12), (12, 8))
    b.dyn(PADS, (0, 11), (10, 11), (12, 5)).dyn("bass", (0, 10), (8, 12), (12, 9))
    b.dyn(["keysL1", "keysL3"], (0, 8), (8, 10), (12, 8)).dyn(["keysR1", "keysR3"], (0, 7), (8, 10), (12, 7))
    b.dyn("percL", (0, 3), (8, 5), (10, 2))

    # -----------------------------------------------------------------------------------------------------------------
    # w-outro, 8 x 4/4: the room empties. The pianist recalls Jolly line 1 and the head of line 2 behind the beat,
    # the bass slows to long notes and the brushes stop; the window's wind returns. Am7b5 -> D7b9 with F-sharp:
    # the way into G minor. In the last two bars a far ring bell (right) strikes the dominant: Region 5 has begun.
    b = P.block("w-outro", 8)
    ep = ("r:1 D5:1 D5:0.5 D5:1 D5:0.5 C5:1 C5:0.5 C5:2.5 Bb4:1 Bb4:1 Bb4:0.5 Bb4:1 D5:4.5 "
          "G4:1 G4:1 G4:0.5 G4:1.5 Eb5:2 C5:2 A4:1.5 F#4:2.5 r:4")
    b.line("pluckL1", ep, inst=TINE, human=1)
    comp(b, OUTRO_PROG, against=[ep])
    b.line("bass", "Bb1:2 F2:2 G1:2 D2:2 Eb2:4 D2:4 C2:4 A1:4 D2:8")
    b.line("percL", brushes(3, 4) + " r:20")
    b.line("bellR", place(32, (26, "D6:2"), (29, "A5:1.5"), (F(61, 2), "D6:1.5")), inst="r04_farbell")
    b.line("pluckR1", place(32, (26, "D7:2"), (29, "A6:1.5"), (F(61, 2), "D7:1.5")), inst="r04_strike")
    b.line("padL1", "r:24 F#3:8")
    b.line("padL2", "r:24 C4:8")
    b.line("padL3", "r:24 Eb4:8")
    b.line("atmos", "r:16 G5:6 B5:4 A5:6", inst="r04_wind")
    b.fcurve("sid1", (0, 150), (8, -100)).fcurve("sid5", (0, 150), (8, -100)).fcurve("sid8", (6, -200), (8, 0))
    b.dyn("pluckL1", (0, 9), (8, 7)).dyn(["keysL1", "keysL3"], (0, 8), (8, 5)).dyn(["keysR1", "keysR3"], (0, 7), (8, 4))
    b.dyn("bass", (0, 10), (8, 8)).dyn("percL", (0, 3), (3, 2)).dyn(PADS, (0, 4), (8, 4)).dyn("atmos", (0, 3), (8, 3))
