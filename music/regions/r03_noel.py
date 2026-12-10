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

Hark! the Herald Angels Sing, one verse of 20 bars with a 2-bar intro and a 3-bar "amen":
- an organ whose one-frame chord carries a fast vibrato (the Leslie), its low-pass swelling with the phrases;
- a walking bass with chromatic approach notes; soft organ "chops" on two and four;
- the tune on a singing pulse that scoops into its long notes from a tone below; glides into leaps;
- "Joyful all ye nations rise" is answered by the backing singers (left, in thirds) with "join the triumph of the
  skies" (call and response); from "with angelic host" the backing sings thirds below the tune and soft hand claps
  join on two and four; gospel colours (a passing B diminished, the flat-seventh E-flat 9);
- the last "glory to the newborn King" again, slower, with a plagal amen, ending on F7, the dominant of Region 4.
See NOTES-r03.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, delayed, counter_line, inner_voices, split_at  # noqa: F401
from instruments import inst, pwm, pw_sweep, fenv, vib, breath, grace
from idiom import walking, chord_arp, stabs, tag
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
    # --- Hark! ---
    # The singer (right, SID 6 filter on channel 3): a pulse whose width breathes slowly, late vibrato; the scoop
    # twin rises into the note from a tone below over three frames (the gospel lift on long notes).
    "r03_singer": inst("pulse", [3, 6, 12, 8], pulse=pwm(0.40, 0.50, 80, start=0.44), filt=fenv("3000Hz", 2, "lowpass"),
                       vibrato=vib(0.10, 5.2, 18, 20)),
    "r03_scoop": inst("pulse", [3, 6, 12, 8], pulse=pwm(0.40, 0.50, 80, start=0.44), table=grace("pulse", -2, 3),
                      filt=fenv("3000Hz", 2, "lowpass"), vibrato=vib(0.10, 5.2, 18, 20)),
    # Backing singers (left, SID 2 filter on channel 3 and SID 2 voice 1): a soft square, slow attack.
    "r03_backing": inst("pulse", [5, 6, 11, 8], pulse=pwm(0.44, 0.50, 120), filt=fenv("1400Hz", 3, "lowpass")),
    "r03_backing2": inst("triangle", [5, 6, 11, 8]),
    # Organ (SID 8 filter): a one-frame chord with a fast vibrato (the Leslie), a low-pass that the phrases swell.
    "r03_organ": inst("pulse", [4, 0, 15, 8], pw=0.5, vibrato=vib(0.10, 6.5), filt=fenv("1100Hz", 4, "lowpass")),
    # Organ chops on two and four (SID 5 filter): a one-frame chord that the low-pass shuts at once.
    "r03_chop": inst("pulse", [0, 5, 0, 4], pw=0.5, filt=fenv("2200Hz", 6, "lowpass", (-30, 8))),
    # Walking bass (SID 4 filter): a round square, phase reset.
    "r03_gbass": inst("pulse", [0, 8, 7, 7], pw=0.5, filt=fenv("700Hz", 6, "lowpass", (-3, 30)), hr=("test", 2)),
    # Hand claps (SID 7 voice 2): a short noise burst.
    "r03_clap": inst("noise", [1, 4, 0, 4], table=[{"wave": "noise", "note": "D6"}]),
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

H_INTRO = "F:1 F7/Eb:1 Bb/D:1 Bbm6/Db:1 F/C:1 D7:1 Gm7:1 C7:1"
H1 = "F:2 F/A:2 Dm7:1 F/A:1 Bbmaj7:1 C7:1 F:2 Dm7:1 Gm7:1 F/C:1 C7:1 F:2"
H2 = "F:2 Dm9:2 Bb:1 F/A:1 Gm7:1 C7:1 Am7:1 C/E:1 Em7:1 A7:1 Dm7:1 G7:1 C:2"
H3 = "F/C:1 Am7:1 F7:1 Bb:1 Gm7:1 F/A:1 Dm7:1 C:1 Dm7:1 F/A:1 F7/Eb:1 Bb/D:1 Gm7:1 F/A:1 Dm7:1 C7:1"
H4 = "Bb:2 Bdim7:1 F/C:1 Gm7:1 F/A:1 Bb:2 C7/E:1 F:1 Dm7:2 Bb6:1 C7:1 F:2"
H5 = "Gm:2 Bdim7:1 F/C:1 Gm7:1 F/A:1 Bb:1 Eb9:1 C7/E:1 F:1 Dm7:2 F/C:1 C7:1 F:2"
H_TAG = "Bbmaj7:1 F/A:1 Dm7:2 Bb/C:1 C7:1 Bb/F:2 F:2 F7:2"
HARK = " ".join([HARK_1, HARK_2, HARK_3, HARK_3, HARK_4, HARK_5])          # 80 beats
H_PROG = " ".join([H1, H2, H3, H4, H5])
H_TAG_TUNE = GLORY + " F4:4"
# The singer's ad-libs above the backing singers' tune (bars 13-20), in the held notes and the line ends.
HARK_ADLIB = place(32, (6, "D6:0.5 F6:0.5 D6:1"), (14, "C6:0.5 D6:0.5 C6:1"), (22, "D6:0.5 F6:0.5 D6:1"),
                   (30, "A5:0.5 C6:0.5 F6:1"))                                              # 12 beats


def _sing(line):
    """The singer's line: long notes (a dotted quarter or more) scoop up from a tone below; leaps of a fourth or more
    glide."""
    out, prev = [], None
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        if n == "r":
            out.append(tok)
            continue
        m = midi(n)
        g = "/" if prev is not None and abs(m - prev) >= 5 else ""
        ins = "r03_scoop" if F(d) >= F(3, 2) and not g else "r03_singer"
        out.append(f"{g}{n}@{ins}:{d}")
        prev = m
    return " ".join(out)


def _hark():
    # Intro, 2 bars: the organ and the walking bass, a plagal walk down (F F7/Eb Bb/D Bbm6/Db) and a turnaround.
    b = P.block("n-hark-in", 2, fpb=FPB3_H)
    b.line("padL1", chord_arp(H_INTRO, "F3", "D4", n=3, speed=1, key="horg", inst="r03_organ"))
    b.line("bass", walking(H_INTRO, 29, inst="r03_gbass", unit=1, pattern=("R",), approach=False))
    b.dyn("padL1", (0, 6), (2, 8)).dyn("bass", (0, 9), (2, 10))
    b.fcurve("sid8", (0, -80), (2, 40))

    # The verse, 20 bars.
    T = 80
    b = P.block("n-hark", 20, fpb=FPB3_H)
    tune = octave(HARK, 1)
    # From bar 13 the backing singers take the tune and the singer ad-libs above it in the held notes, four levels
    # under them (the call-and-response turned round).
    lead = place(T, (0, _sing(octave(" ".join([HARK_1, HARK_2, HARK_3]), 1))), (48, HARK_ADLIB))
    b.line("brass", lead)
    # Backing: "join the triumph of the skies" (bars 11-12) in two voices; then the tune with thirds below (13-20).
    resp = octave(HARK_3, 1)
    late = octave(HARK_4 + " " + HARK_5, 1)
    b.line("wind", place(T, (40, resp), (48, late)), inst="r03_backing")
    b.line("pluckL1", place(T, (40, modal(resp, -2)), (48, modal(late, -2))), inst="r03_backing2")
    b.line("padL1", chord_arp(H_PROG, "F3", "D4", n=3, speed=1, key="horg", inst="r03_organ",
                              avoid=sounding_per_chord(H_PROG, [parse_line(tune)])))
    b.line("bass", walking(H_PROG, 29, inst="r03_gbass", unit=1, pattern=("R", "3", "5", "6")))
    b.line("keysR1", stabs(H_PROG, (1, 3), "A3", "F4", n=3, speed=1, length=F(1, 2), key="chop", inst="r03_chop",
                           avoid=sounding_per_chord(H_PROG, [parse_line(tune)])))
    b.line("percR", drums("..x...x." * 20, T, note="C3", unit=F(1, 2), inst="r03_clap"))     # claps from the start
    b.dyn("brass", (0, 11), (8, 12), (10, 12), (11, 8), (12, 8), (20, 8))
    b.dyn("wind", (10, 11), (12, 12), (16, 13), (20, 12)).dyn("pluckL1", (10, 9), (12, 9), (16, 10), (20, 9))
    b.dyn("padL1", (0, 7), (12, 8), (16, 9), (20, 8)).dyn("bass", (0, 10), (12, 11))
    b.dyn("keysR1", (0, 5), (12, 6), (20, 7)).dyn("percR", (0, 3), (12, 4), (20, 5))
    b.fcurve("sid8", (0, 0), (4, 60), (8, 0), (12, 60), (16, 140), (20, 80))

    # Amen, 3 bars: the last "glory to the newborn King" again, slower; plagal Bb/F - F; F7 for Region 4's B-flat.
    b = P.block("n-hark-amen", 3, fpb=FPB3_H)
    b.line("brass", _sing(octave(H_TAG_TUNE, 1)))
    b.line("wind", modal(octave(H_TAG_TUNE, 1), -2), inst="r03_backing")
    b.line("padL1", chord_arp(H_TAG, "F3", "D4", n=3, speed=1, key="horg", inst="r03_organ"))
    b.line("bass", walking(H_TAG, 29, inst="r03_gbass", unit=1, pattern=("R",), approach=False))
    b.dyn("brass", (0, 12), (3, 10)).dyn("wind", (0, 8), (3, 7)).dyn("padL1", (0, 9), (3, 7)).dyn("bass", (0, 10), (3, 9))
    b.fcurve("sid8", (0, 100), (3, -40))
    b.tempo((1, FPB3_H + 4), (2, FPB3_H + 12))
