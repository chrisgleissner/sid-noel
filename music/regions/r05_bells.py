"""Region 5: Bells. Spherical and sublime. Shchedryk / Carol of the Bells (Leontovych, complete, with his own four
voices) from G minor into a bright B-flat reharmonisation, and Ding Dong Merrily on High (Charles Wood's
four-part setting, then a round, a cantus firmus and a mirror canon).

Enters from Region 4's D7(b9) over a dissolving piano (the far ring bell already sounds there) and ends high and
floating on Fm9 -> Bb13sus4 -> Bb13, the dominant of E-flat where Region 6 begins. See NOTES-r05.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, PADS, INSTRUMENTS, beats_of, octave, parse_chord  # noqa: F401
from arrange import arp_token

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (region-local)

# Ring-modulated bells. A bell is two voices of one SID: the bell voice (bellL / bellR) is a triangle with the ring
# bit set, and the voice before it on the chip (pluckL1 / pluckR1) is its ring source. The source is scored as a
# real note (see bell()): a short triangle "strike" an octave above the bell note. Its oscillator keeps running at
# that pitch after its envelope has died, so the bell rings on with sidebands f, 3f, 5f, 7f. (SIDWave's hidden
# `source_note` would do the same, but the renderer's oracle rejects the hidden gate on the source voice.)
INSTRUMENTS["r05_ringbell"] = {
    "waveform": "triangle", "adsr": [0, 10, 0, 11],
    "wavetable": [{"wave": "tri", "ring": True, "note": "+12", "frames": 1}, {"wave": "tri", "ring": True}],
}
# Tolling bell: its source strikes a fifth above, so the lowest sideband is the octave below the written note
# (the hum note of a church bell) under inharmonic partials (2.5f, 3.5f, 5.5f), with the quint audible at the strike.
INSTRUMENTS["r05_toll"] = {"waveform": "triangle", "adsr": [0, 11, 0, 12], "wavetable": [{"wave": "tri", "ring": True}]}
# The ring source's audible part: a short, soft triangle ping.
INSTRUMENTS["r05_strike"] = {"waveform": "triangle", "adsr": [0, 7, 0, 7]}
# Glass: soft triangle for the octave-6 ostinato; the kit's ping-pong echoes (SID 1 left, SID 5 right) turn every
# note into a three-point halo.
INSTRUMENTS["r05_glass"] = {
    "waveform": "triangle", "adsr": [0, 9, 4, 11], "pulse_width": 0.12,
    "wavetable": [{"wave": "pulse", "note": "+12", "frames": 1}, {"wave": "tri", "note": "+0"}],
}
# Far voice: a slow attack that the short gate (a quarter beat, see far()) cuts off at about a quarter of the
# peak, then a long release. The only way to play a decaying SID voice truly quietly.
INSTRUMENTS["r05_far"] = {"waveform": "triangle", "adsr": [11, 0, 15, 10]}
# Resonant swell pad: PWM pulse through a low-pass with resonance 12; the section cutoff curves on SID 8 sweep it.
INSTRUMENTS["r05_swell"] = {
    "waveform": "pulse", "pulse_width": 0.5, "adsr": [11, 8, 12, 12], "legato": True, "hard_restart": {"frames": 0},
    "pulsetable": {"loop": 1, "steps": [{"set": 0.15}, {"add": 3, "frames": 160}, {"add": -3, "frames": 160}]},
    "vibrato": {"depth": 0.04, "rate": 4, "delay": 50, "fade": 80},
    "filtertable": [{"cutoff": "800Hz", "resonance": 12, "type": "lowpass"}],
}
# Sub bass: sustained triangle for octave-1/2 pedals and the cantus firmus.
INSTRUMENTS["r05_sub"] = {"waveform": "triangle", "adsr": [5, 0, 15, 10], "legato": True, "hard_restart": {"frames": 0}}
# Snowfall: soft high noise whose pitch (the noise clock) drifts from note to note under one envelope (legato).
# Socket SID 10, optional. The renderer forces the filter registers of SIDs without a filter owner to zero, so
# there is no band-pass; pitch and level shape it.
INSTRUMENTS["r05_snow"] = {"waveform": "noise", "adsr": [11, 0, 5, 11], "legato": True, "hard_restart": {"frames": 0}}
# Choir flute for inner voices: triangle with a breath chiff, gentle delayed vibrato.
INSTRUMENTS["r05_flute"] = {
    "waveform": "triangle", "adsr": [4, 6, 13, 9],
    "wavetable": [{"wave": "noise", "note": "+12", "frames": 1}, {"wave": "tri", "note": "+0"}],
    "vibrato": {"depth": 0.12, "rate": 5, "delay": 22, "fade": 40},
}

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain scores, quarter note = 1 beat.

# Shchedryk (Mykola Leontovych, 1916), G minor, 3/4. All four voices, checked against the LilyPond score on the
# English Wikipedia article "Shchedryk (song)" (bars 1-32 of the piece; one bar = 3 beats).
OST = "Bb4:1 A4:0.5 Bb4:0.5 G4:1"                       # soprano bars 1-16 and 29-32, alto 17-20, tenor 25-28
UPPER = "D5:1 C5:0.5 D5:0.5 Bb4:1"                      # soprano bars 17-20
CLIMAX = ("G5:1 G5:0.5 G5:0.5 F5:0.5 Eb5:0.5 D5:1 D5:0.5 D5:0.5 C5:0.5 Bb4:0.5 "
          "C5:1 C5:0.5 C5:0.5 D5:0.5 C5:0.5 G4:1 G4:0.5 G4:0.5 G4:1")   # soprano bars 21-24
RUN = "D4:0.5 E4:0.5 F#4:0.5 G4:0.5 A4:0.5 Bb4:0.5 C5:0.5 D5:0.5 C5:1 Bb4:1"  # soprano bars 25-26 and 27-28
ALTO_DESC = "G4:3 F4:3 Eb4:3 D4:3"                      # alto bars 5-8 and 9-12
TENOR_1 = "Eb4:3 Bb3:3 C4:3 G3:3"                       # tenor bars 9-12
TENOR_2 = "D4:3 E4:3 F4:1 Eb4:1 D4:1 G4:0.5 F4:0.5 Eb4:1 D4:1"  # tenor bars 17-20
TENOR_3 = ("D4:1 Eb4:0.5 Eb4:0.5 D4:0.5 C4:0.5 D4:1 D4:0.5 D4:0.5 D4:1 "
           "Eb4:1 Eb4:0.5 Eb4:0.5 F4:0.5 Eb4:0.5 D4:1 D4:0.5 D4:0.5 D4:1")   # tenor bars 21-24
ALTO_RISE = "D4:3 E4:1 F#4:1 G4:1"                      # alto bars 25-26 and 27-28
ALTO_END = "D4:3 C4:3 F4:3 Eb4:3"                       # alto bars 29-32
BASS_END = "F3:3 Eb3:3 D3:3 C3:3"                       # bass bars 29-32


def pul(n):
    """Leontovych's repeated-note bar (quarter, two eighths, quarter) on one pitch."""
    return f"{n}:1 {n}:0.5 {n}:0.5 {n}:1"


# Ding Dong Merrily on High (tune: Branle de l'Official, Arbeau 1589; harmonised by Charles Wood, 1924), B-flat,
# 4/4. All four voices, checked against the LilyPond score on the English Wikipedia article.
DDV = "Bb4:1 Bb4:1 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 F4:3 F4:1 G4:1 Bb4:1 Bb4:1 A4:1 Bb4:2 Bb4:2"      # verse, sung twice
DDV_A = "F4:1 F4:1 G4:0.5 G4:0.5 Eb4:0.5 Eb4:0.5 C4:3 F4:1 F4:1 Eb4:1 C4:1 F4:1 F4:2 F4:2"
DDV_T = "D4:1 Bb3:1 G3:0.5 G3:0.5 C4:0.5 Bb3:0.5 A3:3 Bb3:1 Bb3:1 Bb3:1 C4:1 C4:1 D4:2 D4:2"
DDV_B = "Bb2:1 D3:1 Eb3:0.5 Eb3:0.5 C3:0.5 C3:0.5 F3:3 D3:1 Eb3:1 G3:1 F3:1 F3:1 Bb2:2 Bb2:2"
# Refrain: "Glo-(five-bar melisma)-ri-a, Ho-san-na in ex-cel-sis!"
GLORIA = ("F5:1.5 Eb5:0.5 D5:0.5 Eb5:0.5 F5:0.5 D5:0.5 Eb5:1.5 D5:0.5 C5:0.5 D5:0.5 Eb5:0.5 C5:0.5 "
          "D5:1.5 C5:0.5 Bb4:0.5 C5:0.5 D5:0.5 Bb4:0.5 C5:1.5 Bb4:0.5 A4:0.5 Bb4:0.5 C5:0.5 A4:0.5 "
          "Bb4:1.5 A4:0.5 G4:0.5 A4:0.5 Bb4:0.5 G4:0.5 A4:1.5 G4:0.5 F4:1")            # 23 beats
HOSANNA = "F4:1 G4:1 Bb4:1 Bb4:1 A4:1 Bb4:2 Bb4:2"                                         # 9 beats
DDR = GLORIA + " " + HOSANNA
DDR_A = ("r:1 F4:2 Bb4:1.5 A4:0.5 G4:0.5 F4:0.5 G4:0.5 F4:0.5 Eb4:1 r:1 F4:0.5 Eb4:0.5 D4:1 F4:1 "
         "G4:0.5 F4:0.5 Eb4:0.5 D4:0.5 Eb4:0.5 D4:0.5 C4:1 r:1 D4:0.5 C4:0.5 Bb3:1 D4:1 C4:1 Bb3:1 C4:1 D4:1 "
         "F4:1 Eb4:1 C4:1 F4:1 F4:2 F4:2")
DDR_T = ("r:1 C4:1 D4:1 Bb3:1 C4:1 Bb3:2 C4:1 r:1 A3:1 Bb3:1 G3:1 A3:1 G3:2 A3:1 r:1 F3:1 G3:2 "
         "F3:1 Bb3:1 C4:1 D4:1 Bb3:1 Bb3:1 C4:1 C4:1 D4:2 D4:2")
DDR_B = ("r:1 A3:1 Bb3:1 D3:1 C3:1 D3:1 Eb3:0.5 D3:0.5 C3:1 r:1 F3:1 G3:1 Bb2:1 A2:1 Bb2:1 C3:0.5 Bb2:0.5 A2:1 "
         "r:1 D3:1 Eb3:1 C3:1 F3:1 G3:1 A3:1 Bb3:1 Eb3:1 G3:1 F3:1 F3:1 Bb2:2 Bb2:2")
# The verse in augmentation (every value doubled): the cantus firmus under the second Gloria.
CANTUS = "Bb2:2 Bb2:2 C3:1 Bb2:1 A2:1 G2:1 F2:6 F2:2 G2:2 Bb2:2 Bb2:2 A2:2 Bb2:4 Bb2:4"
# The Gloria melisma in inversion (mirrored around its first note, an octave lower, one bar late): the answer to
# the leader in the second Gloria. The leader falls a step per bar, the mirror rises a step per bar, and the two
# cross in bar 5. Chosen by an exhaustive search over delay, interval and direction, see NOTES-r05.md.
MIRROR = ("F4:1.5 G4:0.5 A4:0.5 G4:0.5 F4:0.5 A4:0.5 G4:1.5 A4:0.5 Bb4:0.5 A4:0.5 G4:0.5 Bb4:0.5 "
          "A4:1.5 Bb4:0.5 C5:0.5 Bb4:0.5 A4:0.5 C5:0.5 Bb4:1.5 C5:0.5 D5:0.5 C5:0.5 Bb4:0.5 D5:0.5 "
          "C5:1.5 D5:0.5 Eb5:1")
DD_HEAD = "Bb4:1 Bb4:1 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 F4:2"     # "Ding dong, merrily on high" in two 3/4 bars

# Snow motif (Eb6 Bb5 C6 in D-flat) in G minor: the region's first sound.
SNOW_GM = "Bb5:0.5 F5:0.5 G5:5"


# ---------------------------------------------------------------------------------------------------------------------
# Local helpers

def rep(cell, n):
    return " ".join([cell] * n)


def tag(line, inst):
    """Give every note of a line an instrument."""
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        out.append(tok if n in ("r", "~") or "@" in n else f"{n}@{inst}:{d}")
    return " ".join(out)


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


def far(line, gate=F(1, 4)):
    """Every note sounds for `gate` beats only (the rest of its value is silence): with r05_far a distant swell."""
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        d = F(d)
        out += [tok] if n == "r" or d <= gate else [f"{n}:{gate}", f"r:{d - gate}"]
    return " ".join(out)


def ping(start, cells, step=None):
    """Alternate cells between the left and the right bell: returns (left items, right items) for place().
    A cell of None is a silent slot."""
    left, right, pos = [], [], F(start)
    for k, cell in enumerate(cells):
        if cell:
            (left if k % 2 == 0 else right).append((pos, cell))
        pos += F(step) if step else beats_of(cell)
    return left, right


def head(line, beats):
    """The first `beats` beats of a line (the cut must fall on a note boundary)."""
    return split_at(line, beats)[0]


def shimmer(b, role, prog, tones, speed, up=1):
    """A chord arpeggio on one voice: chosen chord degrees (indices into the chord's intervals), `up` octaves
    above octave 3. Left and right get different degrees and speeds, so the two SIDs are not mirrors."""
    ev = []
    for sym, d in progression(prog):
        if sym == "r":
            ev.append(("r", d))
            continue
        root, ivs, _ = parse_chord(sym)
        offs = sorted(ivs[t % len(ivs)] % 12 + 12 * (up + (1 if ivs[t % len(ivs)] % 12 < 3 else 0)) for t in tones)
        ev.append((arp_token(root, offs, speed), d))
    b.line(role, ev)


RING = "r05_ringbell"
RING_SOURCE = {"bellL": "pluckL1", "bellR": "pluckR1"}


def bell(b, role, line, inst=RING):
    """A bell line plus its ring source: the same rhythm on the source voice, an octave above (a fifth above for
    the tolling bell), as short strikes."""
    src = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        if n in ("r", "~"):
            src.append(tok)
            continue
        note, _, own = n.partition("@")
        up = 7 if (own or inst) == "r05_toll" else 12
        src.append(f"{name(midi(note) + up)}@r05_strike:{d}")
    b.line(role, line, inst=inst)
    b.line(RING_SOURCE[role], " ".join(src))


def build():
    global b
    # -----------------------------------------------------------------------------------------------------------------
    # b-intro, 8 x 3/4: out of Region 4's dissolve. The snow motif in G minor on a ring bell (right), answered an
    # octave higher from the left; snowfall noise; the resonant pad swells from silence; two tolling bells; the
    # octave-1 pedal arrives as a floor. No arpeggio, no melody instrument.
    b = P.block("b-intro", 8, meter="3/4", seg=2)
    bell(b, "bellR", place(24, (1, SNOW_GM), (14, tag("G4:3 r:3 G4:3", "r05_toll"))))
    bell(b, "bellL", place(24, (F(15, 2), octave(SNOW_GM, 1)), (17, tag("D4:3 r:3 D4:1", "r05_toll"))))
    b.line("padL1", "r:6 G3:18", inst="r05_swell")
    b.line("padL2", "r:6 D4:18", inst="r05_swell")
    b.line("padL3", "r:12 D5:12", inst="r05_swell")
    b.line("bass", "r:12 G1:12", inst="r05_sub")
    b.line("atmos", "C6:10 E6:6 D6:8", inst="r05_snow")
    b.fcurve("sid8", (0, -120), (6, 60), (8, 160)).fcurve("sid1", (0, 150), (8, 150)).fcurve("sid5", (0, 150), (8, 150))
    b.dyn(PADS, (2, 2), (8, 5)).dyn("bass", (4, 4), (8, 5)).dyn("atmos", (0, 6), (8, 4))

    # -----------------------------------------------------------------------------------------------------------------
    # bells1, 16 x 3/4: Leontovych bars 1-16 as he wrote them, set in space. The ostinato alone in octave 6 on the
    # glass voice (centre) with its left and right echoes; the alto's descending G F Eb D on the voice (bars 5-8);
    # two bars without the ostinato where a real D7 turns the harmony (bar 8); then ring bells take the ostinato,
    # left and right in turn, while alto and tenor sing (bars 9-12) and the three lower voices pulse (bars 13-16).
    b = P.block("bells1", 16, meter="3/4", seg=2)
    b.line("lead", place(48, (0, rep(octave(OST, 2), 6))), inst="r05_glass")
    bl, br = ping(24, [octave(OST, 1)] * 6)
    bell(b, "bellL", place(48, *bl))
    bell(b, "bellR", place(48, *br))
    b.line("lead2", place(48, (12, ALTO_DESC + " " + ALTO_DESC)))
    b.line("brass", place(48, (24, TENOR_1)))
    b.line("vib", place(48, (36, rep(pul("G4"), 4))))
    b.line("wind", place(48, (36, " ".join(pul(n) for n in ("C4", "D4", "Eb4", "D4")))), inst="r05_flute")
    b.line("pluckL2", place(48, (36, pul("Eb3")), (42, pul("C4"))))
    b.line("pluckR2", place(48, (39, pul("G3")), (45, pul("G3"))))
    b.line("bass", "G1:21 D2:3 Eb2:3 Bb1:3 C2:3 G1:3 Eb2:3 G1:3 C2:3 G1:3", inst="r05_sub")
    b.line("padL1", "r:6 G3:6 Bb3:6 G3:3 F#3:3 r:12 G3:12", inst="r05_swell")
    b.line("padL2", "r:6 D4:6 D4:6 Bb3:3 A3:3 r:12 C4:3 Bb3:3 C4:3 Bb3:3", inst="r05_swell")
    b.line("padL3", "r:21 C4:3 r:12 Eb4:3 D4:3 Eb4:3 D4:3", inst="r05_swell")
    b.line("atmos", "D6:6 C6:6 r:36", inst="r05_snow")
    b.fcurve("sid8", (0, 100), (6, 250), (8, 400), (9, 0), (12, -50), (16, 250))
    b.fcurve("sid1", (0, 150), (16, 150)).fcurve("sid5", (0, 150), (16, 150))
    b.dyn("lead", (0, 9), (6, 8)).dyn("lead2", (4, 7), (8, 9), (12, 7)).dyn("brass", (8, 6), (12, 8))
    b.dyn(PADS, (2, 3), (7, 5), (8, 7), (9, 2), (12, 2), (16, 6)).dyn("bass", (0, 5), (16, 6))
    b.dyn("wind", (12, 6), (16, 9)).dyn("atmos", (0, 4), (4, 2))

    # -----------------------------------------------------------------------------------------------------------------
    # bells2, 16 x 3/4: Leontovych bars 17-32, every voice his, on a new floor: the sub bass turns G minor into
    # E-flat Lydian, C9, F13sus4 and B-flat (bars 1-4), the climax phrase sings two octaves up with its halo (bars
    # 5-8), the famous rising run becomes C Lydian-dominant and climbs through three octaves in canon (bars 9-12,
    # the flight), and lands on the ostinato's own B-flat over B-flat major (bars 13-16).
    b = P.block("bells2", 16, meter="3/4", seg=2)
    bl, br = ping(0, [UPPER] * 4 + [None] * 10 + [octave(OST, 1)] * 2, step=3)
    bell(b, "bellL", place(48, *bl))
    bell(b, "bellR", place(48, *br))
    b.line("vib", place(48, (0, rep(OST, 4) + " " + rep(pul("G4"), 4)), (27, octave(RUN, 1))))
    b.line("lead2", place(48, (0, TENOR_2), (24, ALTO_RISE + " " + ALTO_RISE + " " + ALTO_END)))
    b.line("brass", place(48, (12, TENOR_3)))
    b.line("pluckL2", place(48, (0, pul("G3")), (6, pul("G3")), (12, octave(OST, -1)), (18, octave(OST, -1)),
                            (24, rep(octave(OST, -1), 4))))
    b.line("pluckR2", place(48, (3, pul("G3")), (9, pul("G3")), (15, octave(OST, -1)), (21, octave(OST, -1)),
                            (33, tag(octave("D4:0.5 E4:0.5 F#4:0.5 G4:0.5 A4:0.5 Bb4:0.5", 2), "r05_glass"))))
    b.line("lead", place(48, (12, tag(octave(CLIMAX, 1), "chiplead")), (30, octave(RUN, 1)),
                         (36, rep(octave(OST, 2), 2))), inst="r05_glass")
    b.line("wind", place(48, (24, RUN)), inst="r05_flute")
    b.line("bass", "Eb2:3 C2:3 F2:3 Bb1:3 Eb2:3 D2:3 C2:3 Eb2:3 C2:6 D2:6 F2:3 Eb2:3 D2:3 C2:3", inst="r05_sub")
    b.line("padL1", "G3:6 F3:6 G3:3 F3:3 G3:6 D3:11 Eb3:1 F3:3 Eb3:3 D3:3 C3:3", inst="r05_swell")
    b.line("padL2", "Bb3:24 G3:6 C4:6 G3:12", inst="r05_swell")
    b.line("padL3", "r:21 D4:3 E4:6 r:6 Bb3:12", inst="r05_swell")
    shimmer(b, "keysL1", "r:24 C9#11:6 D7:6 r:12", (1, 2, 3), 4)
    shimmer(b, "keysR1", "r:27 C9#11:3 D7:6 r:12", (4, 1, 3), 3, up=2)
    b.fcurve("sid8", (0, 150), (4, 250), (8, 420), (10, 300), (12, 450), (13, 200), (16, 100))
    b.fcurve("sid1", (0, 150), (8, 250), (12, 300), (16, 150)).fcurve("sid5", (0, 150), (8, 250), (12, 300), (16, 150))
    b.dyn("lead", (4, 8), (8, 10), (10, 9), (12, 10), (16, 8)).dyn("lead2", (0, 8), (4, 7), (8, 8), (12, 9), (16, 7))
    b.dyn("brass", (4, 7), (8, 9)).dyn("wind", (8, 8), (10, 9)).dyn(PADS, (0, 5), (8, 8), (12, 9), (13, 6), (16, 5))
    b.dyn("bass", (0, 5), (8, 7), (12, 7), (16, 5)).dyn(["keysL1", "keysR1"], (8, 5), (12, 8))

    # -----------------------------------------------------------------------------------------------------------------
    # b-interlude, 8 x 4/4: stillness. The three-beat ostinato alone on the vibraphone over four-beat bars (3
    # against 4), nothing else for four bars; then one voice sings "Ding dong, merrily on high" and two tolling
    # bells answer over the dominant.
    b = P.block("b-interlude", 8, seg=2)
    b.line("vib", place(32, (0, far(rep(OST, 5))), (18, far(rep(OST, 2)))), inst="r05_far")
    b.line("lead2", place(32, (16, "Bb4:1 Bb4:1 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 F4:3")))
    bell(b, "bellL", place(32, (24, "Bb4:4"), (28, "Bb4:4")), inst="r05_toll")
    bell(b, "bellR", place(32, (26, "F4:4"), (30, "F4:2")), inst="r05_toll")
    b.line("padL1", "r:16 F3:16", inst="r05_swell")
    b.line("padL2", "r:16 Bb3:16", inst="r05_swell")
    b.line("padL3", "r:20 C4:4 D4:4 Eb4:4", inst="r05_swell")
    b.line("bass", "r:16 Bb1:8 F2:8", inst="r05_sub")
    b.line("atmos", "C6:8 E6:8 r:16", inst="r05_snow")
    b.fcurve("sid8", (0, -100), (4, -50), (8, 150))
    b.dyn("lead2", (4, 8), (6, 9)).dyn(PADS, (4, 2), (8, 6)).dyn("bass", (4, 4), (8, 5)).dyn("atmos", (0, 3), (4, 2))

    # -----------------------------------------------------------------------------------------------------------------
    # dingdong1, 16 x 4/4: a chorale. Verse 1: the voice, the vibraphone following two beats later an octave up
    # (canon on the first half-phrase). Verse 2: Wood's four parts, soprano on the flute an octave up, alto, tenor
    # and bass as three real string voices, the bass doubled in octave 1-2. Gloria: Wood's four parts again, the
    # melisma circling left - right - left bar by bar (flute, flugelhorn), the syncopated alto on the voice, each
    # bar announced by a ring bell on the opposite side; "Hosanna in excelsis" from both sides together.
    b = P.block("dingdong1", 16, seg=2)
    sop_l = [(32 + 8 * k, " ".join(DDR.split()[12 * k:12 * k + 6])) for k in range(3)]
    sop_r = [(36 + 8 * k, " ".join(DDR.split()[12 * k + 6:12 * k + 12])) for k in range(2)]
    tail = " ".join(DDR.split()[30:])                     # "A G F | F G Bb Bb A | Bb Bb"
    b.line("lead2", place(64, (0, DDV), (32, DDR_A)))
    b.line("vib", place(64, (2, octave("Bb4:1 Bb4:1 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 F4:3 F4:1 G4:1", 1)), (12, "D6:2")))
    b.line("wind", place(64, (16, octave(DDV, 1)), *sop_l, (55, HOSANNA)), inst="r05_flute")
    b.line("brass", place(64, *sop_r, (52, tail)))
    br, bl = ping(32, ["F6:1", "Eb6:1", "D6:1", "C6:1", "Bb5:1"], step=4)   # opposite the soprano's side
    bell(b, "bellL", place(64, *bl))
    bell(b, "bellR", place(64, *br))
    b.line("padL3", "F4:4 F4:4 G4:2 F4:2 F4:4 " + DDV_A + " r:32", inst="r05_swell")
    b.line("padL2", "D4:4 C4:4 Bb3:2 C4:2 D4:4 " + DDV_T + " " + DDR_T, inst="r05_swell")
    b.line("padL1", "r:16 " + DDV_B + " " + DDR_B, inst="r05_swell")
    b.line("bass", "Bb1:4 F2:4 Eb2:2 F2:2 Bb1:4 " + octave(DDV_B + " " + DDR_B, -1), inst="r05_sub")
    b.fcurve("sid8", (0, 0), (4, 100), (8, 200), (14, 380), (16, 200))
    b.fcurve("sid2", (8, 100), (16, 300)).fcurve("sid6", (8, 0), (16, 250))
    b.dyn("lead2", (0, 9), (2, 10), (4, 8), (8, 8), (14, 10), (16, 8)).dyn("wind", (4, 8), (8, 9), (14, 11), (16, 9))
    b.dyn("brass", (8, 8), (14, 10), (16, 9)).dyn(PADS, (0, 4), (4, 6), (8, 7), (14, 9), (16, 7))
    b.dyn("bass", (0, 4), (4, 5), (14, 6), (16, 5))

    # -----------------------------------------------------------------------------------------------------------------
    # dingdong2, 16 x 4/4: the peal and the flight. Bars 1-8: the verse as a four-part round at one bar's distance
    # in four octaves (reed, voice, vibraphone, glass), a slow bass recolouring it (E-flat Lydian, C9sus, F13sus).
    # Bars 9-14: all ten SIDs. The verse in augmentation is the cantus firmus in the bass; above it the Gloria on
    # the voice (left) answered one bar later by its own inversion on the flugelhorn (right), the Shchedryk ostinato on
    # ring bells in three against four, the melisma's outline in whole notes on the glass descant, string swell
    # and two different arpeggio layers, with one 50 Hz sparkle burst at the peak. Bars 15-16: everything stops;
    # "Hosanna in excelsis" on two ring bells alone over E-flat/B-flat resolving to B-flat.
    b = P.block("dingdong2", 16, seg=2)
    verse2 = DDV + " " + DDV
    b.line("lead2", place(64, (0, verse2), (32, GLORIA)))
    b.line("vib", place(64, (4, head(octave(verse2, 1), 28))))
    b.line("wind", place(64, (8, head(octave(verse2, -1), 24)), (32, octave(CANTUS, 1))), inst="reed")
    b.line("lead", place(64, (12, head(octave(verse2, 2), 20)), (32, "F6:4 Eb6:4 D6:4 C6:5 D6:6")),
           inst="r05_glass")
    b.line("brass", place(64, (36, MIRROR)))
    ol = [(32, octave(OST, 1)), (51, octave(OST, 1))]
    orr = [(48, octave(OST, 1))]
    hl, hr = ping(55, ["F5:1", "G5:1", "Bb5:1", "Bb5:1", "A5:1", "Bb5:2", "Bb5:2"])
    bell(b, "bellL", place(64, *ol, *hl))
    bell(b, "bellR", place(64, *orr, *hr))
    b.line("bass", "r:8 Eb2:8 C2:8 F2:8 " + CANTUS, inst="r05_sub")
    b.line("padL1", "r:8 G3:24 r:24 Bb3:8", inst="r05_swell")
    b.line("padL2", "r:8 D4:16 Eb4:8 D4:4 Eb4:4 D4:4 C4:4 D4:4 D4:2 C4:2 Eb4:4 D4:4", inst="r05_swell")
    b.line("padL3", "r:32 F4:4 G4:4 F4:4 F4:4 G4:2 F4:2 F4:4 G4:4 F4:4", inst="r05_swell")
    shimmer(b, "keysL1", "r:32 Bb69:4 Cm7:4 Bb69:4 F9sus4:4 Gm7:4 Bbmaj7:3 r:9", (1, 2, 3), 4)
    shimmer(b, "keysR1", "r:36 Cm9:4 Bb69:4 F13sus4:4 Gm9:4 r:12", (4, 1, 3), 3, up=2)
    shimmer(b, "keysR3", "r:48 Gm9:4 r:12", (1, 4, 2), 1, up=2)
    b.fcurve("sid8", (0, 0), (4, 150), (8, 250), (12, 400), (14, 480), (14.01, 100), (16, 150))
    b.fcurve("sid1", (0, 200), (8, 250), (13, 350), (16, 150)).fcurve("sid5", (0, 200), (8, 250), (13, 350), (16, 150))
    b.fcurve("sid6", (8, 0), (13, 300), (16, 0))
    b.dyn("lead2", (0, 8), (4, 9), (8, 10), (13, 12), (14, 10)).dyn("wind", (2, 7), (8, 9), (14, 10), (16, 8))
    b.dyn("lead", (3, 7), (8, 8), (12, 10), (14, 9)).dyn("brass", (8, 8), (13, 11), (14, 9))
    b.dyn(PADS, (2, 2), (8, 6), (12, 10), (14, 10), (14.01, 4), (16, 5)).dyn("bass", (2, 5), (8, 8), (14, 10), (16, 6))
    b.dyn(["keysL1", "keysR1", "keysR3"], (8, 5), (12, 9), (14, 6))

    # -----------------------------------------------------------------------------------------------------------------
    # bells3, 12 x 3/4: afterglow. The ostinato's four notes over E-flat Lydian, B-flat and C Dorian: the same
    # notes that opened the region in G minor, now bright. Ring bells left and right, then silence of the ostinato
    # while "Ding dong, merrily on high" passes from the voice to the vibraphone, then the glass in octave 6 with
    # the alto's G F Eb D from bells1 under it, each note now a major colour.
    b = P.block("bells3", 12, meter="3/4", seg=2)
    bl, br = ping(0, [octave(OST, 1)] * 4)
    bell(b, "bellL", place(36, *bl))
    bell(b, "bellR", place(36, *br))
    b.line("lead2", place(36, (12, DD_HEAD), (24, ALTO_DESC)))
    b.line("vib", place(36, (18, octave(DD_HEAD, 1))))
    b.line("lead", place(36, (24, rep(octave(OST, 2), 3))), inst="r05_glass")
    b.line("bass", "Eb2:3 D2:3 C2:3 F2:3 Eb2:3 D2:3 G1:3 F2:3 Eb2:3 D2:3 C2:3 F2:3", inst="r05_sub")
    b.line("padL1", "G3:3 F3:3 G3:3 G3:3 G3:3 F3:3 G3:3 G3:3 G3:3 F3:3 G3:3 G3:3", inst="r05_swell")
    b.line("padL2", "Bb3:36", inst="r05_swell")
    b.line("padL3", "D4:9 Eb4:3 D4:9 Eb4:3 r:12", inst="r05_swell")
    shimmer(b, "keysL1", "Ebmaj9:3 Bb69/D:3 Cm9:3 F13sus4:3 Ebmaj9:3 Bb69/D:3 Gm7:3 F13sus4:3 r:12", (1, 3, 4), 4)
    b.fcurve("sid8", (0, 150), (4, 300), (8, 100), (12, -100)).fcurve("sid1", (0, 200), (12, 100))
    b.fcurve("sid5", (0, 200), (12, 100))
    b.dyn("lead2", (4, 9), (6, 8), (8, 8), (12, 6)).dyn("lead", (8, 8), (12, 6)).dyn(PADS, (0, 6), (4, 7), (12, 4))
    b.dyn("bass", (0, 5), (12, 4)).dyn("keysL1", (0, 6), (8, 4))

    # -----------------------------------------------------------------------------------------------------------------
    # b-outro, 4 x 4/4: high and floating, no bass until the pivot: the upper voice once more on the glass, one
    # last ring-bell third from the two sides, Fm9 -> Bb13sus4 -> Bb13 (dominant of E-flat) in high strings.
    b = P.block("b-outro", 4, seg=2)
    b.line("lead", place(16, (0, "D6:1 C6:0.5 D6:0.5 Bb5:2"), (8, "G6:2 Eb6:2 F6:2 D6:0.75")), inst="r05_glass")   # ends early: its echoes finish inside the region
    bell(b, "bellL", place(16, (4, "D6:4")))
    bell(b, "bellR", place(16, (5, "Bb5:3")))
    b.line("padL1", "D4:4 D4:4 C4:4 C4:4", inst="r05_swell")
    b.line("padL2", "F4:4 F4:4 Eb4:4 Eb4:2 D4:2", inst="r05_swell")
    b.line("padL3", "C5:4 Bb4:4 Ab4:8", inst="r05_swell")
    b.line("bass", "r:8 F2:4 Bb1:4", inst="r05_sub")
    b.line("atmos", "r:4 D6:6 C6:6", inst="r05_snow")
    b.fcurve("sid8", (0, 100), (2, 250), (4, -50)).fcurve("sid1", (0, 150), (4, 100)).fcurve("sid5", (0, 150), (4, 100))
    b.dyn("lead", (0, 8), (4, 6)).dyn(PADS, (0, 6), (2, 7), (4, 5)).dyn("bass", (2, 3), (4, 4)).dyn("atmos", (1, 2), (4, 4))
