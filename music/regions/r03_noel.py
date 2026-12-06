"""Region 3: Noel. A consort of canons, F major and D Dorian, 75 BPM (40 frames per beat), flowing 3/4.

Renaissance polyphony on the SID: no arpeggios, no chords, no drums, only independent lines. The First Noel is
sung by one viol alone, then in canon at the octave two bars later (a bare two-part bicinium, left and right),
then in three voices entering downwards (a narrow treble, a viol, a filtered-sawtooth sackbut) two bars apart,
then in D Dorian (the tune moved down two steps of the scale, so that its major sixths become Dorian ones)
again in three voices, the middle one at half speed. The viols are wide square waves whose width drifts over seconds; nothing has vibrato
except the two voices of the landing.

Then a stretto over a long dominant pedal: the opening of the tune ("The first Noel the angel did say") enters
every two bars, then every bar, then every beat, in diatonic thirds, until four lines converge on one C held by
two voices with slow vibratos at different rates, so that the unison beats (the moment to look up). The coda is
the last line of Hark! the Herald Angels Sing ("Glory to the newborn King") in 4/4, sequenced upwards through F,
G minor and A minor, ending on F7, the dominant of Region 4's B-flat. See NOTES-r03.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, delayed, counter_line, inner_voices, split_at  # noqa: F401
from instruments import inst, pwm, pw_sweep, fenv, vib, breath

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
    # Viols: wide square waves, very slow width drift, a gentle bow attack; no vibrato. Each a different drift.
    "r03_violA": inst("pulse", [4, 6, 11, 8], pulse=pwm(0.42, 0.5, 240, start=0.47, reset=False)),
    "r03_violB": inst("pulse", [4, 6, 11, 8], pulse=pwm(0.4, 0.5, 310, start=0.44, reset=False)),
    "r03_violC": inst("pulse", [5, 6, 11, 8], pulse=pwm(0.38, 0.48, 270, start=0.4, reset=False)),
    # Treble: a narrower recorder-like pulse with a breath.
    "r03_treble": inst("pulse", [3, 7, 10, 7], pulse=pwm(0.3, 0.38, 120, start=0.33), table=breath("pulse")),
    # Sackbut: a sawtooth through a low-pass that opens a little on each note (SID 4's filter).
    "r03_sackbut": inst("sawtooth", [4, 7, 11, 8], filt=fenv("450Hz", 6, "lowpass", (6, 20), (-3, 30))),
    # The landing: two pulses on one note, vibratos at different slow rates, so the unison beats; their widths
    # sweep across each other (one opens, one narrows) over the held note.
    "r03_uniA": inst("pulse", [8, 4, 13, 12], pulse=pw_sweep(0.14, 0.5, 600), vibrato=vib(0.07, 0.45, 0, 0)),
    "r03_uniB": inst("pulse", [9, 4, 12, 12], pulse=pw_sweep(0.5, 0.14, 600), vibrato=vib(0.07, 0.75, 0, 0)),
    # Hark coda: the tune on a brighter viol, the chorale in the viols, the sackbut as bass.
    "r03_herald": inst("pulse", [3, 6, 12, 8], pulse=pwm(0.34, 0.46, 90, start=0.4)),
})

V = {"A": ("pluckL1", "r03_violA"), "B": ("pluckR1", "r03_violB"), "C": ("pluckL2", "r03_violC"),
     "D": ("pluckR2", "r03_violA"), "T": ("bellR", "r03_treble"), "S": ("bass", "r03_sackbut")}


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
    # Solo, 9 bars: one viol, left, the verse; the sackbut's F enters under the last phrase.
    b = P.block("n-solo", 9, meter="3/4", seg=3, fpb=FPB3)
    put(b, "A", "r:2 " + VERSE + " r:1")
    put(b, "S", "F2:3 r:15 F2:9")                  # the pedal bridges the breath before the solo
    b.dyn("pluckL1", (0, 10), (9, 11)).dyn("bass", (6, 7), (9, 8))
    b.fcurve("sid4", (0, -60))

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

    # Coda, 9 bars of 4/4: "Glory to the newborn King" sequenced upwards (F, G minor, A minor, F), chorale-style.
    b = P.block("n-hark", 9, seg=2, fpb=FPB3)
    tune = " ".join([GLORY, modal(GLORY, 1), modal(GLORY, 2), octave(GLORY, 1)]) + " Eb5:4"
    prog = ("F:2 C/E:1 F:1 Bb:1 C7sus4:1 F:2 "
            "Gm:2 Dm/F:1 Gm:1 C:1 Dm7:1 Gm:2 "
            "Bbmaj7:2 C:1 Am:1 Dm:1 Bb:1 Am:2 "
            "Dm7:2 Bb/D:1 F/C:1 Bb:1 C7sus4:1 F:2 F7:4")
    b.line("bellR", with_inst(tune, "r03_herald"))
    bass = bass_line(prog, 36, inst="r03_sackbut")
    b.line("bass", bass)
    alto, tenor = inner_voices(prog, 2, "F3", "D5", against=[tune, bass], key="hark")
    put(b, "A", tenor)
    put(b, "B", alto)
    b.dyn("bellR", (0, 11), (9, 12)).dyn("bass", (0, 11), (9, 11)).dyn(["pluckL1", "pluckR1"], (0, 10), (9, 10))
