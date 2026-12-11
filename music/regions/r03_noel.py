"""Region 3: Noel. The First Noel as a consort of canons (F major and D Dorian, 75 BPM, flowing 3/4), then Hark! the
Herald Angels Sing as an uplifting chorale with a soft gospel lilt (F major, 94 BPM, 4/4). Release 1.0.2.

The First Noel keeps the form the user loves (canons, stretto, the closing swell); 1.0.2 refines its sound and
balance only. Renaissance polyphony on the SID: no arpeggios, no chords, no drums, only independent lines. The tune
in canon at the octave two bars later (a bare two-part bicinium, left and right), then in three voices entering
downwards (a narrow treble, a viol, a filtered-sawtooth sackbut) two bars apart, then in D Dorian (the tune moved
down two steps of the scale) again in three voices, the middle one at half speed. Then a stretto over a long
dominant pedal: the opening of the tune enters every two bars, then every bar, then every beat, in diatonic thirds,
until four lines converge on one C held by two voices with slow vibratos at different rates (the moment to look
up), while the sackbut's filter swells. 1.0.2 refinements: every viol on a filtered channel has its own low-pass
(a region no longer inherits the previous region's filter there); the viols get a slow vibrato that only long
notes reach, and a bow that bites (the low-pass opens on the stroke); the sackbut blats; the opening solo of 1.0.1
was cut so that Hark! fits (Canon I already opens with the tune alone).

Hark! the Herald Angels Sing, one verse of 20 bars with a 2-bar intro and a 3-bar "amen", recomposed after the first
1.0.2 export (the user found its one-frame Leslie organ chord and diminished passing chords menacing): a festive
town band with bells. The cornet sings the tune, two horns hold the chorale, the tuba plays oom-pah, a glockenspiel
rings broken chords in the middle-high register under the tune (quarter notes, then eighths), a flute descant rises
above the last eight bars, sleigh bells on two and four. Plain diatonic harmony with Mendelssohn's secondary
dominants; the last "glory to the newborn King" again, slower, with a plagal amen, ending on F7 for Region 4.
See NOTES-r03.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, delayed, counter_line, inner_voices, split_at  # noqa: F401
from instruments import inst, pwm, pw_sweep, fenv, vib, breath  # noqa: F401
from idiom import walking, tag
from trad import drums

FPB3 = 40

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in F, quarter note = 1 beat.

# The First Noel (traditional English, Gilbert 1823 / Sandys 1833). Standard hymn version, transposed to F.
NOEL_PH = ("F4:1.5 G4:0.5 A4:0.5 Bb4:0.5 C5:2 D5:0.5 E5:0.5 F5:1 E5:1 D5:1 C5:2 D5:0.5 E5:0.5 "
           "F5:1 E5:1 D5:1 C5:1 D5:1 E5:1 F5:1 C5:1 Bb4:1")              # 7 bars
NOEL_REF = ("F4:1.5 G4:0.5 A4:0.5 Bb4:0.5 C5:2 F5:0.5 E5:0.5 D5:2 D5:1 C5:2 D5:0.5 E5:0.5 "
            "F5:1 E5:1 D5:1 C5:1 D5:1 E5:1 F5:1 C5:1 Bb4:1")             # "Noel, Noel ... King of Israel"
PICK = "A4:0.5 G4:0.5"
VERSE = PICK + " " + NOEL_PH + " A4:2"       # 24 beats from the pickup
REFRAIN = PICK + " " + NOEL_REF + " A4:3"    # 25 beats from the pickup
NOEL = ("r:2 " + PICK + " " + NOEL_PH + " A4:2 " + PICK + " " + NOEL_PH + " A4:2 " + PICK + " " + NOEL_REF + " A4:3")
LINE = NOEL[len("r:2 "):]                     # 73 beats from the first pickup

# Hark! The Herald Angels Sing (Mendelssohn 1840, arr. Cummings 1855), in F, 4/4.
HARK_1 = "C4:1 F4:1 F4:1.5 E4:0.5 F4:1 A4:1 A4:1 G4:1 C5:1 C5:1 C5:1.5 Bb4:0.5 A4:1 G4:1 A4:2"
HARK_2 = "C4:1 F4:1 F4:1.5 E4:0.5 F4:1 A4:1 A4:1 G4:1 C5:1 G4:1 G4:1.5 E4:0.5 E4:1 D4:1 C4:2"
HARK_3 = "C5:1 C5:1 C5:1 F4:1 Bb4:1 A4:1 A4:1 G4:1"
HARK_4 = "D5:1 D5:1 D5:1 C5:1 Bb4:1 A4:1 Bb4:2 G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 A4:2"
HARK_5 = "D5:1.5 D5:0.5 D5:1 C5:1 Bb4:1 A4:1 Bb4:2 G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 F4:2"
GLORY = "G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 F4:2"          # "glory to the newborn King", 8 beats

F_MAJOR = [65, 67, 69, 70, 72, 74, 76]        # F G A Bb C D E
D_DORIAN = [62, 64, 65, 67, 69, 71, 72]       # D E F G A B C


def modal(line, steps=0, src=F_MAJOR, dst=None):
    """Move a line by scale steps; with `dst`, re-read its scale degrees in another mode (F major -> D Dorian)."""
    dst = dst or src

    def f(m):
        oc, pc = divmod(m - src[0], 12)
        deg = min(range(7), key=lambda i: abs((src[i] - src[0]) - pc))
        k = deg + steps
        o2, d2 = divmod(k, 7)
        return dst[d2] + 12 * (oc + o2)
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        out.append(tok if n == "r" else f"{name(f(midi(n)))}:{d}")
    return " ".join(out)


# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Viols: wide square waves, very slow width drift, a gentle bow attack. Each a different drift and a slow
    # vibrato that only long notes reach (it starts after 0.9 s). Viols on a filter owner's channel (SIDs 3 and 7)
    # have their own low-pass whose cutoff bites open on the bow stroke; the others pass unfiltered.
    "r03_violA": inst("pulse", [4, 6, 11, 8], pulse=pwm(0.42, 0.5, 240, start=0.47, reset=False),
                      vibrato=vib(0.05, 4.4, 45, 40)),
    "r03_violB": inst("pulse", [4, 6, 11, 8], pulse=pwm(0.4, 0.5, 310, start=0.44, reset=False),
                      vibrato=vib(0.05, 4.9, 45, 40)),
    "r03_violC": inst("pulse", [5, 6, 11, 8], pulse=pwm(0.38, 0.48, 270, start=0.4, reset=False),
                      filt=fenv("1500Hz", 3, "lowpass", (20, 6), (-5, 24)), vibrato=vib(0.05, 4.6, 45, 40)),
    "r03_violD": inst("pulse", [4, 6, 11, 8], pulse=pwm(0.42, 0.5, 260, start=0.46, reset=False),
                      filt=fenv("1700Hz", 3, "lowpass", (20, 6), (-5, 24)), vibrato=vib(0.05, 5.2, 45, 40)),
    # Treble: a narrower recorder-like pulse with a breath.
    "r03_treble": inst("pulse", [3, 7, 10, 7], pulse=pwm(0.3, 0.38, 120, start=0.33), table=breath("pulse")),
    # Sackbut: a sawtooth through a low-pass that blats open on each note and settles (SID 4's filter).
    "r03_sackbut": inst("sawtooth", [4, 7, 11, 8], filt=fenv("450Hz", 7, "lowpass", (14, 5), (-4, 30))),
    # The landing: two pulses on one note, vibratos at different slow rates, so the unison beats; their widths
    # sweep across each other (one opens, one narrows) over the held note.
    "r03_uniA": inst("pulse", [8, 4, 13, 12], pulse=pw_sweep(0.14, 0.5, 600), vibrato=vib(0.07, 0.45, 0, 0)),
    "r03_uniB": inst("pulse", [9, 4, 12, 12], pulse=pw_sweep(0.5, 0.14, 600), vibrato=vib(0.07, 0.75, 0, 0)),
    # --- Hark! (1.0.3: a festive town band with bells) ---
    # Cornet (the tune, right, SID 6 filter on channel 3): a wide pulse that swells in, its width breathing slowly,
    # a late gentle vibrato; an open low-pass without resonance.
    "r03_cornet": inst("pulse", [3, 6, 12, 8], pulse=pwm(0.42, 0.50, 90, start=0.46), filt=fenv("3200Hz", 1, "lowpass"),
                       vibrato=vib(0.08, 5.0, 24, 24)),
    # Horns (the held chorale): a soft square through an open low-pass, slow swell (SID 2 filter, channel 3); the
    # second horn a plain triangle.
    "r03_horn": inst("pulse", [6, 6, 11, 9], pulse=pwm(0.44, 0.50, 140, start=0.48), filt=fenv("1800Hz", 1, "lowpass")),
    "r03_horn2": inst("triangle", [6, 6, 11, 9]),
    # Glockenspiel (SID 8 filter left wide open): a triangle struck an octave up for one frame, each note its own
    # gate, ringing out.
    "r03_glock": inst("triangle", [0, 8, 0, 8], table=[{"wave": "tri", "note": "+12", "frames": 1}, {"wave": "tri", "note": "+0"}],
                      filt=fenv("6000Hz", 0, "lowpass"), hr=("test", 2)),
    # Descant flute (SID 5 filter left open): a triangle with a breath and a late vibrato.
    "r03_flute": inst("triangle", [4, 6, 11, 8], table=[{"wave": "noise", "note": "+12", "frames": 1}, {"wave": "tri", "note": "+0"}],
                      filt=fenv("6000Hz", 0, "lowpass"), vibrato=vib(0.07, 5.4, 30, 30)),
    # Tuba (SID 4 filter): oom-pah, a round pulse under a gentle low-pass, no resonance; phase reset.
    "r03_tuba": inst("pulse", [1, 7, 9, 6], pw=0.5, filt=fenv("900Hz", 1, "lowpass"), hr=("test", 2)),
    # Sleigh bells (SID 7 voice 2): a very short, high noise.
    "r03_jingle": inst("noise", [1, 3, 0, 3], table=[{"wave": "noise", "note": "A7"}]),
})

V = {"A": ("pluckL1", "r03_violA"), "B": ("pluckR1", "r03_violB"), "C": ("pluckL2", "r03_violC"),
     "D": ("pluckR2", "r03_violD"), "T": ("bellR", "r03_treble"), "S": ("bass", "r03_sackbut")}


def _bridge(note, line, beats=3):
    """`line` with a soft pedal `note` in the first `beats` of its leading rest: it bridges the breath between
    two sections (a silence of more than a second fails the capture's silence check)."""
    head, _, rest = line.partition(" ")
    n, d = head.split(":")
    assert n == "r" and F(d) > beats, line[:40]
    return f"{note}:{beats} r:{F(d) - beats} {rest}"


def put(b, key, line):
    role, ins = V[key]
    b.line(role, with_inst(line, ins))


def build():
    # Canon I, 27 bars: a bicinium. Left leads; right follows two bars later an octave down.
    T = 81
    b = P.block("n-canon1", 27, meter="3/4", seg=3, fpb=FPB3)
    lead = place(T, (2, LINE))
    put(b, "A", lead)
    put(b, "B", delayed(lead, 6, -12, T))
    put(b, "S", "F2:3 r:78")                        # the pedal bridges the breath between the sections
    b.dyn("pluckL1", (0, 11), (27, 11)).dyn("pluckR1", (0, 10), (27, 11)).dyn("bass", (0, 7))

    # Canon II, 29 bars: three voices entering downwards two bars apart: treble, viol (right), sackbut.
    T = 87
    b = P.block("n-canon2", 29, meter="3/4", seg=3, fpb=FPB3)
    top = place(T, (2, LINE))
    put(b, "T", top)
    put(b, "B", delayed(top, 6, -12, T))
    put(b, "S", _bridge("F2", delayed(top, 12, -24, T)))
    b.dyn("bass", (0, 10), (29, 11)).dyn("pluckR1", (0, 10), (29, 11)).dyn("bellR", (0, 9), (29, 10))
    b.fcurve("sid4", (0, -60), (29, 40))

    # Canon III, 29 bars: D Dorian. The tune re-read on the Dorian scale on the left viol; the right viol an
    # octave down at half speed; the sackbut two octaves down, four bars later.
    b = P.block("n-dorian", 29, meter="3/4", seg=3, fpb=FPB3)
    dor = place(T, (2, modal(LINE, dst=D_DORIAN)))
    # the right viol sings it at half speed (a canon by augmentation): it reaches only the second phrase
    v2 = cut(place(T + 200, (5, augment(octave(modal(LINE, dst=D_DORIAN), -1), 2))), T)
    v3 = _bridge("D2", delayed(dor, 12, -24, T))
    put(b, "A", dor)
    put(b, "B", v2)
    put(b, "S", v3)
    b.dyn("pluckL1", (0, 11), (29, 11)).dyn("pluckR1", (0, 10), (29, 11)).dyn("bass", (0, 9), (29, 11))
    b.fcurve("sid4", (0, 40), (29, 80))

    # Stretto, 24 bars over a C pedal: the head ("F G A Bb C") enters every two bars, then every bar, then every
    # beat, a diatonic third higher each time, in four viols and the treble; the lines converge on C5, held by
    # two voices whose vibratos beat against each other.
    T = 72
    b = P.block("n-stretto", 24, meter="3/4", seg=3, fpb=FPB3)
    head = "F4:1.5 G4:0.5 A4:0.5 Bb4:0.5 C5:2"
    order = [(1, "T"), (-1, "B"), (-3, "A"), (-5, "D"), (-7, "C")]          # from the top down, a third apart
    entries = [(at0 + i * gap, st, k) for at0, gap in ((0, 6), (30, 3), (45, 1.5)) for i, (st, k) in enumerate(order)]
    lines = {k: [] for k in "ABCDT"}
    for at, st, k in entries:
        lines[k].append((at, modal(head, st)))
    for k, items in lines.items():
        notes = []
        for i, (at, ln) in enumerate(items):
            nxt = items[i + 1][0] if i + 1 < len(items) else 54
            body = ln.rsplit(" ", 1)
            last = body[1].rsplit(":", 1)[0]
            hold = nxt - at - 3
            notes.append((at, body[0] + f" {last}:{hold}"))
        put(b, k, place(T, *notes))
    put(b, "S", "C2:54 C2:18")
    b.line("vib", "r:54 C5:18", inst="r03_uniA")
    b.line("lead2", "r:54 C5:18", inst="r03_uniB")
    b.dyn(["pluckL1", "pluckR1", "pluckL2", "pluckR2", "bellR"], (0, 9), (14, 12), (17, 9))
    b.dyn("bass", (0, 9), (17, 12), (24, 9)).dyn(["vib", "lead2"], (17, 11), (24, 9))
    b.fcurve("sid4", (0, 0), (17, 200), (24, -50))

    _hark()


# ---------------------------------------------------------------------------------------------------------------------
# Hark! the Herald Angels Sing

FPB3_H = 32         # 94 BPM
F_MAJ = F_MAJOR

# Plain diatonic hymn harmony in F with Mendelssohn's secondary dominants (A7 - Dm7 - G7 - C), added sixths and a
# major seventh for colour; no diminished chords, no flat-side borrowing. Ends on F7 for Region 4's B-flat.
H_INTRO = "F:2 Bb/F:1 F:1 Gm7:1 F/A:1 Bb6:1 C7:1"
H1 = "F:2 F/A:2 Dm7:1 F/A:1 Bbmaj7:1 C7:1 F:2 Dm7:1 Gm7:1 F/C:1 C7:1 F:2"
H2 = "F:2 F6:2 Bb:1 F/A:1 Gm7:1 C7:1 Am7:1 C/E:1 Em7:1 A7:1 Dm7:1 G7:1 C:2"
H3 = "F/C:1 Am7:1 F7:1 Bb:1 Gm7:1 F/A:1 Dm7:1 C:1 F/A:1 Dm7:1 F7:1 Bb:1 Gm7:1 F/A:1 Dm7:1 C7:1"
H4 = "Bb:2 Bb6:1 F/C:1 Gm7:1 F/A:1 Bb:2 C7/E:1 F:1 Dm7:2 Bb6:1 C7:1 F:2"
H5 = "Gm7:2 Bb6:1 F/C:1 Gm7:1 F/A:1 Bb:2 C7/E:1 F:1 Dm7:2 F/C:1 C7:1 F:2"
H_TAG = "Bbmaj7:1 F/A:1 Dm7:2 Bb/C:1 C7:1 Bb/F:2 F:2 F7:2"
HARK = " ".join([HARK_1, HARK_2, HARK_3, HARK_3, HARK_4, HARK_5])          # 80 beats
H_PROG = " ".join([H1, H2, H3, H4, H5])
H_TAG_TUNE = GLORY + " F4:4"
# The flute's descant over bars 13-20 (H4, H5), above the tune.
H_DESCANT = ("F6:2 G6:1 A6:1 Bb6:1 A6:1 F6:2 E6:1 F6:1 A6:1 F6:1 D6:1 E6:1 F6:2 "
             "Bb6:2 G6:1 A6:1 G6:1 A6:1 Bb6:2 G6:1 A6:1 F6:2 A6:1 G6:1 F6:2")                 # 32 beats


def _bells(prog, lo, hi, pattern, unit, key, against=(), inst="r03_glock"):
    """Glockenspiel broken chords: per chord the voiced tones (low to high) in `pattern` order (indices, "-" a rest),
    one struck note every `unit` beats, each with its own gate; voicings keep clear of semitones against the tune."""
    avoid = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else None
    out = []
    for sym, d, notes in voiced(prog, 3, lo, hi, key=key, avoid=avoid):
        n = int(F(d) / F(unit))
        for j in range(n):
            s = pattern[j % len(pattern)]
            out.append(f"r:{unit}" if notes is None or s == "-" else f"{name(notes[int(s)])}@{inst}:{unit}")
        rem = F(d) - n * F(unit)
        if rem:
            out.append(f"r:{rem}")
    return " ".join(out)


def _hark():
    """Hark! the Herald Angels Sing, 1.0.3: a festive town band in the snow. The cornet sings the tune (all 20
    bars), two horns hold the chorale underneath, the tuba plays oom-pah (root on one, fifth on three), sleigh
    bells shake on two and four, and a glockenspiel rings broken chords above the horns in the middle-high
    register: quarter notes in the first half, eighths from "joyful all ye nations", always under the tune. From
    "with angelic host" a flute descant rises above the tune. The amen
    slows; the bells ring the last chord. No fast arpeggios and no resonant filters anywhere in the carol."""
    # Intro, 2 bars: a horn fanfare chord, the tuba and the bells.
    b = P.block("n-hark-in", 2, fpb=FPB3_H)
    hi_, lo_ = inner_voices(H_INTRO, 2, "A3", "F4", key="hhorn")
    b.line("wind", tag(hi_, "r03_horn")).line("pluckL1", tag(lo_, "r03_horn2"))
    b.line("padL1", _bells(H_INTRO, "A4", "A5", "0122", F(1, 2), "hglock"))
    b.line("bass", walking(H_INTRO, 33, inst="r03_tuba", unit=1, pattern=("R", "-", "5", "-"), approach=False))
    b.dyn("wind", (0, 7), (2, 9)).dyn("pluckL1", (0, 7), (2, 8)).dyn("padL1", (0, 7), (2, 8)).dyn("bass", (0, 9), (2, 10))

    # The verse, 20 bars.
    T = 80
    b = P.block("n-hark", 20, fpb=FPB3_H)
    tune = octave(HARK, 1)
    b.line("brass", with_inst(tune, "r03_cornet"))
    # Horns: the held chorale in two voices under everything.
    hi_, lo_ = inner_voices(H_PROG, 2, "A3", "F4", against=(tune,), key="hhorn")
    b.line("wind", tag(hi_, "r03_horn"))
    b.line("pluckL1", tag(lo_, "r03_horn2"))
    # Bells: quarter-note broken chords (bars 1-8), eighths from bar 9.
    p1 = progression(H_PROG)
    first = " ".join(f"{s}:{d}" for s, d in p1[:sum(1 for _ in _upto(p1, 32))])
    rest_ = " ".join(f"{s}:{d}" for s, d in p1[len(first.split()):])
    b.line("padL1", _bells(first, "A4", "A5", "012-", F(1), "hglock", against=(tune,)) + " "
           + _bells(rest_, "A4", "A5", "0121", F(1, 2), "hglock", against=(cut_from(tune, 32),)))
    # Descant (bars 13-20): a flute above the tune, in contrary motion, climbing to a high B-flat in bar 18.
    b.line("keysR1", "r:48 " + with_inst(H_DESCANT, "r03_flute"))
    b.line("bass", walking(H_PROG, 33, inst="r03_tuba", unit=1, pattern=("R", "-", "5", "-"), approach=False))
    b.line("percR", drums("..x...x." * 8 + "..x.x.x." * 12, T, note="C3", unit=F(1, 2), inst="r03_jingle"))
    b.dyn("brass", (0, 11), (8, 12), (12, 12), (20, 12))
    b.dyn("wind", (0, 7), (8, 8), (12, 8), (13, 9), (20, 9)).dyn("pluckL1", (0, 7), (12, 8), (20, 8))
    b.dyn("padL1", (0, 6), (8, 7), (12, 7), (20, 7)).dyn("bass", (0, 10), (12, 10), (20, 11))
    b.dyn("keysR1", (12, 7), (16, 8), (20, 8)).dyn("percR", (0, 3), (8, 4), (20, 4))

    # Amen, 3 bars: the last "glory to the newborn King" again, slower; plagal Bb/F - F; F7 for Region 4's B-flat.
    b = P.block("n-hark-amen", 3, fpb=FPB3_H)
    b.line("brass", with_inst(octave(H_TAG_TUNE, 1), "r03_cornet"))
    b.line("wind", modal(octave(H_TAG_TUNE, 1), -2), inst="r03_horn")
    lo_ = inner_voices(H_TAG, 1, "A3", "E4", against=(octave(H_TAG_TUNE, 1),), key="hhorn")[0]
    b.line("pluckL1", tag(lo_, "r03_horn2"))
    b.line("padL1", _bells(H_TAG, "A4", "A5", "012-", F(1), "hglock", against=(octave(H_TAG_TUNE, 1),)))
    b.line("bass", walking(H_TAG, 33, inst="r03_tuba", unit=1, pattern=("R",), approach=False))
    b.dyn("brass", (0, 12), (3, 10)).dyn("wind", (0, 8), (3, 7)).dyn("pluckL1", (0, 7), (3, 6))
    b.dyn("padL1", (0, 7), (3, 6)).dyn("bass", (0, 10), (3, 9))
    b.tempo((1, FPB3_H + 4), (2, FPB3_H + 12))


def _upto(items, beats):
    """The leading chords of a progression that fill exactly `beats` beats."""
    t = F(0)
    for s, d in items:
        if t >= beats:
            return
        yield s, d
        t += F(d)


def cut_from(line, beats):
    """A note string from beat `beats` on (whole tokens)."""
    out, t = [], F(0)
    for tok in line.split():
        d = F(tok.rsplit(":", 1)[1])
        if t >= beats:
            out.append(tok)
        t += d
    return " ".join(out)
