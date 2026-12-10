"""Region 8: Gloria. Angels We Have Heard on High as radiant counterpoint and an expansive dialogue between
instruments, F major, 4/4 at 83 BPM (36 frames per beat), the last stanza at 94. Release 1.0.2.

Every Gloria melisma is a conversation: its bars are passed between instruments across the stereo field, and from
the second stanza the melisma runs in canon (a follower a bar later and a fourth lower, so the falling sequence
sounds in thirds; in the last stanza a second follower two bars later and a seventh lower adds the fifths), always
below the tune. Each instrument is its own SID gesture:
- the seraph, the verse tune (right, SID 6 filter): a square whose width breathes, through a high-pass that leaves
  it airy, vibrato after the note settles;
- the viola (left, SID 2 filter): a sawtooth through a band-pass that opens over the note (a vowel that brightens);
- the cornett (right, SID 6 voice 1): a pulse that narrows a little as it sounds;
- the glass (left, SID 3 voice 3): a triangle with a one-frame pulse sparkle an octave up;
- the halo: two one-frame chords, left (SID 1, rising) and right (SID 8, two frames per tone, falling), quiet;
- harps (SIDs 3 and 7 filters), a pizzicato bass that walks in quarters, timpani that fall a fifth onto the note.
Form: intro; stanza 1 (the seraph's verse, the melisma passed between viola and cornett); stanza 2 (the viola's
verse with the seraph's echoes at the phrase ends; the Gloria in canon, timpani, halo); a 4-bar interlude (the glass
alone with the harps); stanza 3, quiet (the glass sings the verse, the harps answer); stanza 4, everything, faster,
the Gloria in three voices, broadening; the coda turns from F through B-flat and C minor to E-flat 7, the dominant of
Region 9's A-flat. Sample: real crotales on the coda's first chord (volume 30).
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, split_at, cut  # noqa: F401
from instruments import inst, pwm, pw_sweep, fenv, vib
from trad import bass_pattern, broken, chorale
from idiom import chord_arp, walking

USE_SAMPLES = True
FPB8 = 36
FPB8_PUSH = 32

# ---------------------------------------------------------------------------------------------------------------------
# Material: Angels We Have Heard on High (French traditional "Les anges dans nos campagnes"), F major, 4/4.
ANG_VERSE = "A4:1 A4:1 A4:1 C5:1 C5:1.5 Bb4:0.5 A4:2 A4:1 G4:1 A4:1 C5:1 A4:1.5 G4:0.5 F4:2"     # 16 beats
ANG_MELISMA = ("C5:2 D5:0.5 C5:0.5 Bb4:0.5 A4:0.5 Bb4:2 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 "
               "A4:2 Bb4:0.5 A4:0.5 G4:0.5 F4:0.5 G4:1.5 C4:0.5 C4:2")                       # 16 beats
ANG_EXC1 = "F4:1 G4:1 A4:1 Bb4:1 A4:2 G4:2"                                                    # 8 beats
ANG_EXC2 = "F4:1 G4:1 A4:1 Bb4:1 A4:2 G4:2 F4:4"                                               # 12 beats
VERSE = ANG_VERSE + " " + ANG_VERSE                                                            # 32 beats
V_PROG = "F:2 Dm:1 F/C:1 C:2 F:2 F:1 C/E:1 F:1 Am:1 Dm:1 C:1 F:2"
M_PROG = "F:4 Bb:4 F:2 Dm:2 C:2 C7:2"
E1_PROG = "F:1 C/E:1 Dm:1 Bb:1 F/C:2 C:2"
E2_PROG = "F:1 C/E:1 Dm:1 Bb:1 F/C:2 C7:2 F:4"
STANZA = " ".join([VERSE, ANG_MELISMA, ANG_EXC1, ANG_MELISMA, ANG_EXC2])                        # 84 beats
S_PROG = " ".join([V_PROG, V_PROG, M_PROG, E1_PROG, M_PROG, E2_PROG])
INTRO = "F:4 Bb/F:4 C7/E:4 F:4"
CODA = "F:4 Bb:4 Cm7:4 Eb7:4"
# The seraph's echoes of the viola's verse (stanza 2): the phrase ends, an octave up, in the held notes.
ECHO = place(32, (6, "C6:0.5 A5:0.5 F5:1"), (14, "G5:0.5 F5:0.5 E5:0.5 F5:0.5"), (22, "C6:0.5 Bb5:0.5 A5:1"),
             (30, "A5:0.5 G5:0.5 F5:1"))

F_MAJ = [65, 67, 69, 70, 72, 74, 76]


def steps(line, k):
    """The line moved by k steps of the F major scale."""
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        if n == "r":
            out.append(tok)
            continue
        m = midi(n)
        oc, pc = divmod(m - F_MAJ[0], 12)
        deg = min(range(7), key=lambda i: abs((F_MAJ[i] - F_MAJ[0]) - pc))
        o2, d2 = divmod(deg + k, 7)
        out.append(f"{name(F_MAJ[d2] + 12 * (oc + o2))}:{d}")
    return " ".join(out)


def seg(line, a, e):
    """The part of `line` from beat a to beat e."""
    return split_at(split_at(line, a)[1], e - a)[0]


def dialogue(at, a, b):
    """The melisma split bar by bar between two roles: {role: [(beat, phrase)]} for melismas starting at `at`."""
    out = {a: [], b: []}
    for start in at:
        for k in range(4):
            out[a if k % 2 == 0 else b].append((start + 4 * k, seg(ANG_MELISMA, 4 * k, 4 * k + 4)))
    return out


def follower(k):
    """The melisma's follower: a bar later and a fourth lower (k = 1), or two bars later and a seventh lower (k = 2);
    it stops where the leader's melisma ends."""
    shift = {1: -3, 2: -6}[k]
    return " ".join(["r:" + str(4 * k), cut(steps(ANG_MELISMA, shift), 16 - 4 * k)])


# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Seraph (right, SID 6 filter on channel 3): a pulse whose width breathes quickly, a high-pass that sweeps from
    # about 1200 Hz down to 500 Hz over each note (air at the onset, then the fundamental), late vibrato.
    "r08_seraph": inst("pulse", [3, 6, 11, 8], pulse=pwm(0.34, 0.50, 28, start=0.44),
                       filt=fenv("1200Hz", 3, "highpass", (-4, 30)),
                       vibrato=vib(0.08, 6.0, 24, 24)),
    # The seraph's first call in the intro, through a low-pass (SIDWave sets up a SID's filter from the owner's first
    # instrument; a low-pass there is what a region render's lead-in expects).
    "r08_seraph_lp": inst("pulse", [3, 6, 11, 8], pulse=pwm(0.40, 0.50, 70, start=0.46), filt=fenv("2600Hz", 2, "lowpass"),
                          vibrato=vib(0.08, 6.0, 24, 24)),
    # Viola (left, SID 2 filter on channel 3): a sawtooth through a band-pass that opens over the note.
    "r08_viola": inst("sawtooth", [4, 6, 11, 8], filt=fenv("700Hz", 7, "bandpass", (6, 40), (1, 80)),
                      vibrato=vib(0.07, 5.4, 26, 26)),
    # Cornett (right, SID 6 voice 1, unfiltered): a pulse that narrows a little as it sounds.
    "r08_cornett": inst("pulse", [2, 6, 11, 7], pulse=pw_sweep(0.50, 0.36, 50), vibrato=vib(0.06, 5.6, 28, 26)),
    # Glass (left, SID 3 voice 3, unfiltered): a one-frame pulse sparkle an octave up, then a triangle.
    "r08_glass": inst("triangle", [2, 6, 11, 8], table=[{"wave": "pulse", "note": "+12", "frames": 1},
                                                       {"wave": "tri", "note": "+0"}], vibrato=vib(0.05, 5.0, 30, 30)),
    # Halo: one-frame chords (SID 1 left, SID 8 right), a soft low-pass.
    "r08_halo": inst("pulse", [6, 6, 9, 9], pw=0.5, filt=fenv("1800Hz", 4, "lowpass")),
    # Harps (SIDs 3 and 7 filters): plucked triangles under a closing low-pass.
    "r08_harp": inst("triangle", [0, 8, 3, 8], filt=fenv("2400Hz", 3, "lowpass", (-6, 40))),
    # Pizzicato bass (SID 4 filter): walking quarters.
    "r08_pizz": inst("triangle", [0, 7, 3, 7], filt=fenv("700Hz", 3, "lowpass"), hr=("test", 2)),
    # Timpani (SID 4 voice 2): a noise frame, then a triangle falling a fifth onto the note.
    "r08_timp": inst("triangle", [1, 9, 0, 9], table=[{"wave": "noise", "note": "C5", "frames": 1},
                                                     {"wave": "tri", "note": "+7", "slide_to": "+0", "frames": 4},
                                                     {"wave": "tri", "note": "+0"}], hr=("test", 2)),
    # Inner chorale for the last stanza (SID 8 filter, with the halo's SID): soft sawtooth.
    "r08_choir": inst("sawtooth", [8, 6, 11, 10], filt=fenv("900Hz", 2, "lowpass")),
})


def _harps(b, prog):
    b.line("pluckL2", broken(prog, [0, 1, 2, 1], "F3", "D4", unit=F(1, 2), key="hL", inst="r08_harp"))
    b.line("pluckR2", broken(prog, [2, 1, 0, 1], "A3", "F4", unit=F(1, 2), key="hR", inst="r08_harp"))


def _halo(b, prog, against):
    av = sounding_per_chord(prog, [parse_line(a) for a in against])
    b.line("keysL1", chord_arp(prog, "C5", "A5", n=3, speed=1, key="haloL", inst="r08_halo", avoid=av))
    b.line("padL1", chord_arp(prog, "A4", "F5", n=3, speed=2, key="haloR", inst="r08_halo", shape=(2, 1, 0), avoid=av))


def _stanza(name, fpb, k, level=0):
    """One stanza (21 bars): verse 32 beats, melisma 16, "in excelsis" 8, melisma 16, "in excelsis Deo" 12."""
    b = P.block(name, 21, fpb=fpb)
    exc = place(84, (48, ANG_EXC1), (72, ANG_EXC2))
    mel_at = (32, 56)
    if k in (1, 4):              # the seraph sings the verse and the "in excelsis"
        lead = place(84, (0, VERSE), (32, ANG_MELISMA), (48, ANG_EXC1), (56, ANG_MELISMA), (72, ANG_EXC2)) if k == 4 \
            else place(84, (0, VERSE), (48, ANG_EXC1), (72, ANG_EXC2))
        b.line("brass", lead, inst="r08_seraph")
    elif k == 2:                 # the viola sings the verse, the seraph echoes; the seraph leads the Gloria
        b.line("wind", place(84, (0, VERSE)), inst="r08_viola")
        b.line("brass", place(84, (0, ECHO), (32, ANG_MELISMA), (48, ANG_EXC1), (56, ANG_MELISMA), (72, ANG_EXC2)),
               inst="r08_seraph")
    else:                        # stanza 3, quiet: the glass sings, harps and pizzicato only
        b.line("lead2", place(84, (0, VERSE), (48, ANG_EXC1), (72, ANG_EXC2)), inst="r08_glass")

    if k in (1, 3):              # the melisma passed bar by bar between two instruments
        d = dialogue(mel_at, "wind", "pluckR1") if k == 1 else dialogue(mel_at, "pluckR1", "lead2")
        for role, items in d.items():
            ins = {"wind": "r08_viola", "pluckR1": "r08_cornett", "lead2": "r08_glass"}[role]
            if role == "lead2":      # the glass also sings the verse and the excelsis in stanza 3
                items = items + [(0, VERSE), (48, ANG_EXC1), (72, ANG_EXC2)]
            b.line(role, place(84, *items), inst=ins)
    else:                        # the Gloria in canon below the seraph
        f1 = place(84, *[(at, follower(1)) for at in mel_at])
        b.line("pluckR1" if k == 2 else "wind", f1, inst="r08_cornett" if k == 2 else "r08_viola")
        if k == 4:
            f2 = place(84, *[(at, follower(2)) for at in mel_at])
            b.line("lead2", f2, inst="r08_glass")
            b.line("pluckR1", steps(exc, -2), inst="r08_cornett")      # the alto, a third under "in excelsis"
    if k == 3:      # stanza 3: one harp only, in quarters, under the glass
        b.line("pluckL2", broken(S_PROG, [0, 2, 1, 2], "F3", "D4", unit=1, key="hL3", inst="r08_harp"))
    else:
        _harps(b, S_PROG)
    b.line("bass", walking(S_PROG, 29, inst="r08_pizz", unit=1, approach=False,
                           pattern=("R", "-", "5", "-") if k == 3 else ("R", "3", "5", "8")))
    if k in (2, 4):
        _halo(b, S_PROG, [STANZA])
        b.line("kick", place(84, *[(at + 4 * j, n) for at in (32, 56) for j, n in enumerate(("F2:1", "F2:1", "F2:1", "C2:1"))],
                             (72, "F2:1"), (76, "C2:1"), (80, "F2:1")), inst="r08_timp")
        b.dyn("kick", (8, 8), (18, 10))
    if k == 4:
        for role, ln in zip(("padL2", "padL3"), chorale(S_PROG, 2, "A3", "F4", key=name, avoid=[STANZA])):
            b.line(role, ln, inst="r08_choir")
    lead_role = {1: "brass", 2: "wind", 3: "lead2", 4: "brass"}[k]
    b.dyn(lead_role, (0, 11 + level), (8, 12 + level), (21, 12 + level))
    if k == 2:
        b.dyn("brass", (0, 7), (8, 7), (9, 12), (21, 12))
    if k in (1, 3):
        other = ["wind", "pluckR1"] if k == 1 else ["pluckR1"]
        b.dyn(other, (8, 11 + level), (14, 12 + level), (21, 11 + level))
    else:
        b.dyn("pluckR1" if k == 2 else "wind", (8, 8), (21, 9))
        if k == 4:
            b.dyn("lead2", (8, 7), (21, 8)).dyn("pluckR1", (12, 8), (21, 8)).dyn(["padL2", "padL3"], (0, 5), (14, 7), (21, 6))
    b.dyn(["pluckL2", "pluckR2"], (0, 6 if k != 3 else 7)).dyn("bass", (0, 9 + max(level, 0)))
    if k in (2, 4):
        b.dyn(["keysL1", "padL1"], (8, 4), (14, 6), (21, 5))
    b.fcurve("sid2", (0, 0), (14, 60), (21, 0))
    if k == 4:
        b.tempo((18, fpb + 4), (19, fpb + 8), (20, fpb + 12))
    else:
        b.tempo((20, fpb + 4))


def build():
    # Intro, 4 bars: harps and pizzicato; the halo opens.
    b = P.block("g-intro", 4, fpb=FPB8)
    _harps(b, INTRO)
    b.line("bass", bass_pattern(INTRO, 29, ("R", "-", "5", "-"), 1, inst="r08_pizz"))
    b.line("keysL1", chord_arp(INTRO, "C5", "A5", n=3, speed=1, key="haloL", inst="r08_halo"))
    b.line("brass", "r:8 C5:2 Bb4:1 A4:1 G4:3 r:1", inst="r08_seraph_lp")
    b.dyn(["pluckL2", "pluckR2"], (0, 6), (4, 8)).dyn("bass", (0, 9)).dyn("keysL1", (0, 3), (4, 5)).dyn("brass", (2, 8))

    _stanza("g-s1", FPB8, 1)
    _stanza("g-s2", FPB8, 2, level=1)

    # Interlude, 4 bars: the glass plays the melisma alone over the harps.
    b = P.block("g-inter", 4, fpb=FPB8)
    b.line("lead2", ANG_MELISMA, inst="r08_glass")
    _harps(b, M_PROG)
    b.line("bass", bass_pattern(M_PROG, 29, ("R", "-", "-", "-"), 1, inst="r08_pizz"))
    b.dyn("lead2", (0, 10)).dyn(["pluckL2", "pluckR2"], (0, 7)).dyn("bass", (0, 8))
    b.tempo((3, FPB8 + 4))

    _stanza("g-s3", FPB8, 3, level=-1)
    _stanza("g-s4", FPB8_PUSH, 4, level=1)

    # Coda, 4 bars: F, B-flat, C minor, E-flat 7; real crotales on the first chord.
    b = P.block("g-coda", 4, fpb=FPB8)
    b.line("brass", "C5:4 D5:4 Eb5:4 Db5:4", inst="r08_seraph_lp")     # ends SID 6 in low-pass (the cycle wraps)
    _harps(b, CODA)
    b.line("bass", bass_pattern(CODA, 29, ("R", "-", "-", "-"), 1, inst="r08_pizz"))
    b.line("padL1", chord_arp(CODA, "A4", "F5", n=3, speed=2, key="haloR", inst="r08_halo",
                              avoid=sounding_per_chord(CODA, [parse_line("C5:4 D5:4 Eb5:4 Db5:4")])))
    b.dyn("brass", (0, 11), (4, 9)).dyn(["pluckL2", "pluckR2"], (0, 7), (4, 5)).dyn("bass", (0, 9)).dyn("padL1", (0, 6), (4, 4))
    b.tempo((2, FPB8 + 4), (3, FPB8 + 12))
    # SAMPLE HOOK: real crotales on the coda's first chord, where the ensemble has thinned to the harps.
    if USE_SAMPLES:
        _sample(b, 0, "crotale_c6", 30, note=77)


def _sample(b, beat, name_, vol, note=None):
    """One sampler hit (optional enhancement; never a part)."""
    try:
        from digi import digi
    except ImportError:
        return
    digi(b, beat, name_, vol=vol, pan=8, note=note)
