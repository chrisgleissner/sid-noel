"""Region 4: Window. We Wish You a Merry Christmas as a clockwork hocket in 5/4 (94 BPM, 32 frames per beat,
B-flat: dry, close, pointillist), with Jolly Old Saint Nicholas in its own 4/4 as the gentle, funny middle.

We Wish You is never played by one voice: its notes are handed from voice to voice across the stereo field
(hocket), so the tune exists only between six short, dry plinks. The 3/4 tune is re-barred in 5/4 (3 + 2), so its
accents land somewhere new every bar; one statement (pickup and eight 3/4 bars) is exactly five 5/4 bars.
Underneath, sixteenth-note arpeggios that are one gate per chord (8 frames per step), filter-blip bass on the 3 + 2,
noise ticks and a wood-block triangle program instead of drums. The user loves this hocket; 1.0.2 keeps it and only
rebalances it: with every SID at volume 15 the arpeggios on SIDs 1 and 5 are 9.5 dB louder than in 1.0.1, so their
levels drop by three steps (the centre arpeggio on SID 8 by two). 1.0.3 made the arpeggios friendlier: a lighter
pulse with a gentle width drift, open low-pass filters with low resonance, and major-mode chords (no b9s).

Form: the clock assembles itself one voice at a time; the hocket enters (We Wish four times); then Jolly Old Saint
Nicholas, a childhood memory in 4/4 at 83 BPM (36 frames per beat), two verses:
- verse 1: a toy piano (left; its hammer lands a semitone sharp for two frames) over a tiptoeing staccato bass,
  pizzicato chords on two and four and a tick-tock; the secret lines ("don't you tell a single soul", "whisper what
  you'll bring to me") are whispered on the right, a breath and a thin pulse through a high-pass, with the band
  hushed;
- verse 2: the tune in the bassoon (left, low, gliding into its leaps), the toy piano's hand-written answer above it
  on the tune's repeated-note motif; the secrets whispered again, an octave lower; "tell me if you can" glides home.
Then the ladder: "we wish you a merry Christmas" climbs by whole tones through six keys (every root once) and lands
in B-flat an octave higher; the region takes itself apart voice by voice and stops on D7, where Region 5's ring bell
is already sounding. Sample: a real wood block opens Jolly (volume 30). See NOTES-r04.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, transpose, octave, augment, hocket, arp_line, with_inst  # noqa: F401
from instruments import inst, fenv, pwm, ring, vib
from idiom import walking, stabs
from trad import afterbeats

FPB4 = 32          # 94 BPM
M = "5/4"
BAR = 5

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
# Jolly Old Saint Nicholas (American, 1860s), checked against the lead sheet published by singing-bell.com (F
# major, 2/4 there; values doubled here). Lines 2 and 4 start on the low sixth.
JOLLY_L1 = "D5:1 D5:1 D5:1 D5:1 C5:1 C5:0.5 C5:2.5 Bb4:1 Bb4:1 Bb4:1 Bb4:0.5 D5:4.5"
JOLLY_L2 = "G4:1 G4:1 G4:1 G4:1 F4:1 F4:0.5 Bb4:2.5 F4:1 Bb4:1 C5:1 D5:0.5 C5:4.5"
JOLLY_L4 = JOLLY_L2[:-len("C5:4.5")] + "Bb4:4.5"                                    # "tell me if you can"
JOLLY = " ".join([JOLLY_L1, JOLLY_L2, JOLLY_L1, JOLLY_L4])                             # 64 beats, 16 bars of 4/4
JOLLY_CELL = "D5:0.5 D5:0.5 D5:0.5 D5:0.5 C5:0.5 C5:0.5 C5:1"                       # 4 beats
# Jolly's harmony: Bb, ii-V, a D7 under the held D (V of vi); E-flat and C7/E under "don't you tell"; a chromatic
# Bb - Bb7/Ab - Gm7 in line 3; E diminished and a plagal Ebmaj7 at the end.
J_L1 = "Bb:4 Cm7:2 F7:2 Bb:2 Gm:2 Gm7:2 D7:2"
J_L2 = "Eb:2 C7/E:2 Bb/F:2 Bb:2 Gm7:2 C7:2 F:2 F7:2"
J_L3 = "Bb:4 Cm7:2 F7:2 Bb:2 Bb7/Ab:2 Gm7:2 D7:2"
J_L4 = "Eb:2 Edim7:2 Bb/F:4 Cm7:2 F7:2 Bb:2 Ebmaj7:1 Bb:1"
J_PROG = " ".join([J_L1, J_L2, J_L3, J_L4])
# Verse 2: the toy piano's answer above the bassoon, on the repeated-note motif; it keeps the secrets (rests).
TOY_CTR = ("r:2 F5:0.5 F5:0.5 F5:0.5 F5:0.5 Eb5:2 Eb5:2 D5:2 Bb4:2 r:1 G4:0.5 A4:0.5 C5:2 r:16 "
           "D5:1 F5:1 Bb5:2 G5:2 A5:2 Bb5:2 Ab5:2 G5:2 F#5:2 r:8 Eb5:2 C5:1 A4:1 Bb4:2 G4:1 F4:1")
FPB4_J = 36        # Jolly, 83 BPM

VERSE = WISH_PICKUP + " " + WISH       # 25 beats = five 5/4 bars
# Harmony of a statement (pickup, then one chord per 3/4 bar of the tune). H1: the tune's own fifths
# (I - VI9 - ii - V - III7 - vi - ii V - I); H2: IVmaj9 on "Christmas", the borrowed bVII, IVmaj9 before the last
# note; TID: E-flat with an added sixth under the repeated F of "tidings for Christmas". 1.0.3 removed the b9s,
# the #11s and the minor iv that made the arpeggios sound dark.
H1 = "F7sus4:1 Bb69:3 G9:3 Cm9:3 F13:3 D7:3 Gm9:3 Cm9:2 F13:1 Bb69:3"
H2 = "F9sus4:1 Bbmaj9:3 Ebmaj9:3 Abmaj9:3 Dm7:3 Ebmaj9/G:3 Eb6:3 Cm9:2 F13:1 Ebmaj9:1.5 Bb69:1.5"
TID = "F13sus4:1 Bb69:3 Dm7/A:3 Gm9:3 Dm7:3 Ebmaj9:3 Eb6:3 Cm9:2 F13:1 Bb69:3"

CLOCK = ("Bbmaj9:3 Ebmaj9/Bb:2 Bbmaj9:3 Ebmaj9/Bb:2 Gm9:3 Ebmaj9:2 Gm9:3 Ebmaj9:2 Cm9:3 Ebmaj9/F:2 "
         "Cm9:3 F13sus4:2 Bbmaj9:3 Ebmaj9/Bb:2 Bbmaj9:3 Gm9:2 Ebmaj9:3 Cm9:2 Ebmaj9/F:3 F13sus4:2")
DORIAN = "Gm9:5 Ebmaj9:5 Cm9:5 Gm9/D:5 " * 3
OUTRO = ("Bbmaj9:5 Gm9:5 Ebmaj9:5 Cm9:5 Gm9:5 Ebmaj9:5 Cm9:5 Am7b5:5 D7sus4:5 D7b9:5 Gm9:5 Ebmaj9/G:5 "
         "Cm9/G:5 Am7b5/G:5 D7b9:15")

# The ladder: "we wish you a merry Christmas" (6 beats) over Imaj9 -> VI9, then again a whole tone higher,
# six times: Bb C D E Gb Ab, reached through G A B Db Eb F. The last dominant (F) returns to B-flat.
MOTIF = "Bb4:1 Bb4:0.5 C5:0.5 Bb4:0.5 A4:0.5 G4:1 G4:1 G4:1"
ROOTS = ["Bb", "C", "D", "E", "Gb", "Ab"]
DOMS = ["G", "A", "B", "Db", "Eb", "F"]
LADDER = " ".join(transpose(MOTIF, 2 * k) for k in range(6))
LADDER_H = " ".join(f"{r}maj9:3 {d}9:3" for r, d in zip(ROOTS, DOMS))

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only): everything short and dry; no vibrato, no pads.

INSTRUMENTS.update({
    # Plink A: a two-octave triangle click, then a square that dies at once; phase reset by the test bit.
    "r04_plinkA": inst("pulse", [0, 7, 0, 5], pw=0.5, table=[{"wave": "tri", "note": "+24", "frames": 1}, {"wave": "pulse"}],
                       hr=("test", 2)),
    # Plink B: an octave pulse click into a triangle with a slightly longer ring.
    "r04_plinkB": inst("triangle", [0, 8, 0, 6], pw=0.45, table=[{"wave": "pulse", "note": "+12", "frames": 1}, {"wave": "tri"}],
                       hr=("test", 2)),
    # The augmented tune: a dry square with a slow width drift, no vibrato.
    "r04_long": inst("pulse", [2, 9, 6, 7], pulse=pwm(0.38, 0.5, 100, start=0.44)),
    # Sixteenth arpeggios (1.0.3): a lighter pulse with a gentle width drift through an open low-pass that closes a
    # little over each chord, low resonance (1.0.2 had a resonant square: it growled).
    "r04_arp": inst("pulse", [0, 9, 7, 6], pulse=pwm(0.30, 0.42, 140, start=0.36), filt=fenv("3000Hz", 2, "lowpass", (-5, 60))),
    # Eighth-note arpeggio in the centre (SID 8): triangle, a gentle fixed low-pass.
    "r04_arpC": inst("triangle", [0, 8, 8, 8], filt=fenv("1500Hz", 4, "lowpass")),
    # Bass: a square blip through a resonant low-pass that snaps shut in half a second.
    "r04_bass": inst("pulse", [0, 7, 5, 4], pw=0.5, filt=fenv("1000Hz", 10, "lowpass", (-25, 24)), hr=("test", 2)),
    # Wood block: a triangle a twelfth up for one frame, then at pitch, very short.
    "r04_wood": inst("triangle", [0, 5, 0, 0], table=[{"wave": "tri", "note": "+19", "frames": 1}, {"wave": "tri", "note": "+0"}],
                     hr=("test", 2)),
    # Ticks: short noise at fixed rates (absolute wavetable notes), an 8 ms attack.
    "r04_tickA": inst("noise", [1, 3, 0, 1], table=[{"wave": "noise", "note": "C7"}]),
    "r04_tickB": inst("noise", [1, 2, 0, 1], table=[{"wave": "noise", "note": "F6"}]),
    # Rim: a noise frame into a high square ping.
    "r04_rim": inst("pulse", [1, 4, 0, 3], pw=0.5, table=[{"wave": "noise", "note": "A6", "frames": 1}, {"wave": "pulse", "note": "E5"}]),
    # Region 5's bell, heard through the window: a ring-modulated triangle (its modulator is pluckR1, silent).
    "r04_farbell": inst("triangle", [0, 10, 0, 11], table=ring("tri", up=12)),
    "r04_mod": inst("triangle", [0, 0, 0, 0], table=[{"wave": "none"}]),
    # The right arpeggio (SID 5): a little softer than the left one and on its own width drift, so the two sides
    # differ (1.0.2: darker, resonance 11).
    "r04_arpR": inst("pulse", [0, 9, 7, 6], pulse=pwm(0.26, 0.40, 110, start=0.34), filt=fenv("2600Hz", 2, "lowpass", (-4, 60))),
    # --- Jolly Old Saint Nicholas ---
    # Toy piano (left, SID 3 filter): the hammer lands a semitone sharp for two frames (a cheap toy), then a square
    # that dies away under a closing low-pass.
    "r04_toy": inst("pulse", [0, 8, 3, 7], pw=0.5, table=[{"wave": "tri", "note": "+1", "frames": 2}, {"wave": "pulse", "note": "+0"}],
                    filt=fenv("2600Hz", 4, "lowpass", (-8, 30)), hr=("test", 2)),
    # The whisper (right, SID 5 filter): two frames of breath, then a thin pulse through a high-pass.
    "r04_whisper": inst("pulse", [3, 5, 9, 6], pw=0.45, table=[{"wave": "noise", "note": "+24", "frames": 2}, {"wave": "pulse", "note": "+0"}],
                        filt=fenv("1300Hz", 5, "highpass")),
    # Bassoon (left, SID 2 filter on channel 3): a reedy pulse through a resonant low-pass; glides into leaps.
    "r04_bassoon": inst("pulse", [2, 6, 10, 7], pw=0.30, filt=fenv("900Hz", 7, "lowpass", (5, 10), (-2, 30)),
                        vibrato=vib(0.07, 5.0, 30, 30)),
    # Tiptoe bass (SID 4 filter): staccato, a resonant low-pass that closes at once.
    "r04_tiptoe": inst("pulse", [0, 6, 0, 5], pw=0.5, filt=fenv("650Hz", 8, "lowpass", (-6, 12)), hr=("test", 2)),
    # Pizzicato chords on two and four (SID 1 filter): a one-frame chord, short.
    "r04_pizz": inst("pulse", [0, 5, 0, 4], pw=0.5, filt=fenv("1500Hz", 3, "lowpass")),
    # Tick and tock of an old clock (SID 7 voice 2 and SID 3 voice 2): fixed triangle pitches, a fifth apart.
    "r04_tick": inst("triangle", [0, 4, 0, 2], table=[{"wave": "tri", "note": "E6"}]),
    "r04_tock": inst("triangle", [0, 4, 0, 2], table=[{"wave": "tri", "note": "A5"}]),
})

HK = ["pluckL1", "pluckR1", "pluckL2", "pluckR2", "bellL", "bellR"]     # left, right, left, right, left, right
PLINK = {"pluckL1": "r04_plinkA", "pluckR1": "r04_plinkB", "pluckL2": "r04_plinkB", "pluckR2": "r04_plinkA",
         "bellL": "r04_plinkB", "bellR": "r04_plinkA"}


def ticks(pattern, note="C3"):
    """A tick line from a pattern of sixteenths: x = a tick, . = silence."""
    out = []
    for ch in pattern.replace(" ", ""):
        out.append(f"{note}:0.25" if ch == "x" else "r:0.25")
    return " ".join(out)


def bass_blips(prog, lo=34):
    """The bass on the 3 + 2: a short root on each chord; on a five-beat chord a second blip (the fifth, or the
    root an octave up) on beat 4."""
    out = []
    for sym, d in progression(prog):
        r = bass_of(sym, lo)
        if d >= 5:
            fifth = r + 7 if r + 7 <= 50 else r - 5
            out.append(f"{name(r)}:0.75 r:2.25 {name(fifth)}:0.5 r:{d - 3.5}")
        elif d >= 2:
            out.append(f"{name(r)}:0.75 r:{d - 0.75}")
        else:
            out.append(f"{name(r)}:{d}")
    return " ".join(out)


def put_hocket(b, line, order, total, at=0, voices=HK, skip=()):
    """Hocket `line` over the voices (indices into `voices`), placed at beat `at` of a block of `total` beats."""
    parts = hocket(line, len(voices), order)
    out = {}
    for v, part in zip(voices, parts):
        if v in skip:
            continue
        out[v] = place(total, (at, with_inst(part, PLINK[v])))
    return out


def merge(total, *dicts):
    """Combine per-voice lines from several hocket passages (rests are overwritten by notes)."""
    acc = {}
    for d in dicts:
        for v, ln in d.items():
            acc.setdefault(v, []).append(ln)
    out = {}
    for v, lines in acc.items():
        notes = []
        for ln in lines:
            ab, _ = to_abs(parse_line(ln))
            notes += ab
        out[v] = " ".join(f"{t}:{d}" for t, d in from_abs(notes, F(total)))
    return out


def build():
    i0 = len(P.blocks)
    _build()
    for b in P.blocks[i0:]:
        _trim(b)


def _trim(b):
    """1.0.2 balance: SIDs 1 and 5 now play at volume 15 (1.0.1: 5), SID 8 at 15 (1.0.1: 10); the arpeggios on them
    come down by three and two steps."""
    for role, k in (("keysL1", 3), ("keysR1", 3), ("padL1", 2)):
        if role in b.curves and not b.name.startswith("w-jolly"):
            b.curves[role] = [(bar, max(1, lv - k)) for bar, lv in b.curves[role]]


def _build():
    # -----------------------------------------------------------------------------------------------------------------
    # Clock, 10 bars: the mechanism assembles itself. A tick; the arpeggio (bar 2); the wood block with the Jolly
    # cell, displaced against the 5/4 (bar 3); the bass (bar 5); the second arpeggio (bar 6); the second tick
    # (bar 8); two plinks try the cell (bars 9-10).
    T = 50
    b = P.block("w-clock", 10, meter=M, seg=2, fpb=FPB4)
    b.line("percL", ticks("....x.x...x...x.x..." + "x...x.x...x...x.x..." * 9), inst="r04_tickA")
    b.line("percR", place(T, (35, ticks(".x..x...x.x..x...x.." * 3))), inst="r04_tickB")
    _arp(b, "keysL1", place(T, (5, arp_line(_cut(CLOCK, 5), n=3, lo="F4", hi="F5", extra=(12,), speed=8, inst="r04_arp", key="arpL"))))
    _arp(b, "keysR1", place(T, (25, arp_line(_cut(CLOCK, 25), n=3, lo="Bb4", hi="Bb5", speed=8, shape="down", inst="r04_arpR", key="arpR"))))
    b.line("kick", place(T, (12, " ".join(["G4:0.5 G4:0.5 G4:0.5 G4:0.5 F4:0.5 F4:0.5 F4:1 r:2"] * 6) + " r:2")), inst="r04_wood")
    b.line("bass", place(T, (20, bass_blips(_cut(CLOCK, 20)))), inst="r04_bass")
    for v, ln in merge(T, put_hocket(b, JOLLY_CELL, [0, 1], T, at=41), put_hocket(b, JOLLY_CELL, [1, 0], T, at=46)).items():
        b.line(v, ln)
    b.dyn("percL", (0, 6), (10, 7)).dyn("percR", (7, 5), (10, 6)).dyn(["keysL1", "keysR1"], (0, 9), (10, 11))
    b.dyn("kick", (2, 8), (10, 9)).dyn("bass", (4, 10), (10, 11)).dyn(["pluckL1", "pluckR1"], (8, 9), (10, 10))
    b.fcurve("sid1", (0, -150), (10, 0)).fcurve("sid5", (5, -150), (10, 0)).fcurve("sid4", (4, -100), (10, 0))

    # -----------------------------------------------------------------------------------------------------------------
    # Hocket I, 20 bars: We Wish four times, each statement hocketed differently: two voices ping-pong (left,
    # right), four voices, the "Good tidings" refrain over all six (left three, then right three), and all six in
    # rotation. Harmony H1, H2 (modal mixture), TID, H1.
    T = 100
    b = P.block("w-hocket1", 20, meter=M, seg=2, fpb=FPB4)
    tune = " ".join([VERSE, VERSE, TIDINGS, VERSE])
    prog = " ".join([H1, H2, TID, H1])
    lines = merge(T, put_hocket(b, VERSE, [0, 1], T, 0), put_hocket(b, VERSE, [0, 1, 2, 3], T, 25),
                  put_hocket(b, TIDINGS, [0, 2, 4, 1, 3, 5], T, 50), put_hocket(b, VERSE, [0, 1, 2, 3, 4, 5], T, 75))
    for v, ln in lines.items():
        b.line(v, ln)
    _arp(b, "keysL1", arp_line(prog, n=3, lo="F4", hi="F5", extra=(12,), speed=8, inst="r04_arp", key="arpL",
                              avoid=_avoid(prog, [tune])))
    _arp(b, "keysR1", place(T, (25, arp_line(_cut(prog, 25), n=3, lo="Bb4", hi="Bb5", speed=8, shape="down",
                                            inst="r04_arpR", key="arpR", avoid=_avoid(_cut(prog, 25), [_cut(tune, 25)])))))
    _arp(b, "padL1", place(T, (50, arp_line(_cut(prog, 50), n=3, lo="D4", hi="D5", speed=16, shape="updown",
                                           inst="r04_arpC", key="arpC", avoid=_avoid(_cut(prog, 50), [_cut(tune, 50)])))))
    b.line("bass", bass_blips(prog), inst="r04_bass")
    b.line("percL", ticks("x...x.x...x...x.x..." * 20), inst="r04_tickA")
    b.line("percR", ticks(".x..x...x.x..x...x.." * 10 + "..x...x.x...x.x...x." * 10), inst="r04_tickB")
    b.line("kick", " ".join(["G4:0.5 r:2.5 G4:0.5 r:1.5"] * 20), inst="r04_wood")
    b.dyn(HK, (0, 11), (10, 12), (20, 12)).dyn(["keysL1", "keysR1"], (0, 10), (20, 10)).dyn("padL1", (10, 7), (20, 9))
    b.dyn("bass", (0, 11), (20, 11)).dyn(["percL", "percR"], (0, 6), (20, 6)).dyn("kick", (0, 8), (20, 8))
    b.fcurve("sid1", (0, 0), (10, 150), (20, 0)).fcurve("sid5", (0, 0), (10, 150), (20, 0))

    _jolly()

    # -----------------------------------------------------------------------------------------------------------------
    # The ladder, 18 bars: a bar of wood block alone, then "we wish you a merry Christmas" climbs by whole tones
    # through six keys over six dominants (all twelve roots) and does not stop until it is home in B-flat, an
    # octave up; then the tune and "Good tidings", everything sounding, the hocket over all six voices.
    T = 90
    b = P.block("w-ladder", 18, meter=M, seg=3, fpb=FPB4)
    prog = "Bbmaj9:4 " + LADDER_H + " " + H2 + " " + TID
    tune = "r:4 " + LADDER + " " + VERSE + " " + TIDINGS
    lines = merge(T, put_hocket(b, LADDER, [0, 1, 2, 3, 4, 5], T, 4), put_hocket(b, VERSE, [1, 0, 3, 2, 5, 4], T, 40),
                  put_hocket(b, TIDINGS, [0, 1, 2, 3, 4, 5], T, 65))
    for v, ln in lines.items():
        b.line(v, ln)
    # the ladder doubled an octave above in the centre, one long note per motif: the line that does not stop
    b.line("lead2", place(T, (4, " ".join(f"{name(midi('D6') + 2 * k)}:3 {name(midi('B5') + 2 * k)}:3" for k in range(6)))),
           inst="r04_long")
    _arp(b, "keysR1", arp_line(prog, n=3, lo="Bb4", hi="Bb5", speed=8, shape="down", inst="r04_arpR", key="arpR", avoid=_avoid(prog, [tune])))
    if FULL_TEXTURES:
        # three arpeggios: left with a sparkle an octave up, right falling, and the pad arpeggio in the middle
        _arp(b, "keysL1", arp_line(prog, n=3, lo="F4", hi="F5", extra=(12,), speed=8, inst="r04_arp", key="arpL",
                                   avoid=_avoid(prog, [tune])))
        _arp(b, "padL1", arp_line(prog, n=3, lo="D4", hi="D5", speed=16, shape="updown", inst="r04_arpC", key="arpC",
                                  avoid=_avoid(prog, [tune])))
        b.dyn("padL1", (0, 7), (8, 10), (18, 9)).fcurve("sid8", (0, 0), (8, 200), (18, 0))
    else:
        # One arpeggio only (keysR1), a guide-tone line on keysL1, and no pad: with three arpeggios, or with padL1
        # playing in this block, the SIDWave 0.11.0 player drops, shifts or mistunes notes in the render windows.
        b.line("keysL1", counter_line(prog, "F4", "Bb5", against=(tune,), inst="r04_arp"))
    b.line("bass", "r:4 " + bass_blips(LADDER_H + " " + H2 + " " + TID), inst="r04_bass")
    b.line("kick", "r:0.5 G4:0.5 G4:0.5 G4:0.5 F4:0.5 F4:0.5 F4:1 " + " ".join(["G4:0.5 r:2.5 G4:0.5 r:2.5"] * 7)
           + " r:44", inst="r04_wood")
    b.line("percL", "r:4 " + ticks("x.x.x.x.x.x.x.x.x.x." * 17 + "x.x."), inst="r04_tickA")
    b.line("percR", "r:40 " + ticks(".x..x...x.x..x...x.." * 10), inst="r04_tickB")
    b.dyn(HK, (0, 11), (8, 13), (18, 12)).dyn("lead2", (0, 7), (8, 11), (9, 7)).dyn(["keysL1", "keysR1"], (0, 9), (8, 12), (18, 11))
    if not FULL_TEXTURES:      # the guide-tone line stays well under the hocket (review item 14)
        b.dyn("keysL1", (0, 6), (8, 8), (18, 7))
    b.dyn("bass", (0, 10), (8, 12), (18, 11)).dyn(["percL", "percR"], (0, 5), (8, 7), (18, 6))
    b.fcurve("sid1", (0, 0), (8, 300), (18, 100)).fcurve("sid5", (0, 0), (8, 300), (18, 100)).fcurve("sid4", (0, 0), (8, 200), (18, 0))

    # -----------------------------------------------------------------------------------------------------------------
    # Outro, 17 bars: the mechanism comes apart. "Good tidings" in fragments, ever fewer voices; the second tick
    # goes (bar 1), the second arpeggio (5), the first tick (9), the wood block (11), the bass (14). G minor
    # arrives through A half-diminished; D7b9 stands for the last three bars, and Region 5's ring bell strikes D.
    T = 85
    b = P.block("w-outro", 17, meter=M, seg=2, fpb=FPB4)
    frag = "F4:1 Bb4:1 Bb4:1 Bb4:1 A4:2"
    frag2 = "D5:1 C5:1 Bb4:1 G4:3"
    lines = merge(T, put_hocket(b, frag, [0, 1, 2, 3], T, 0), put_hocket(b, frag, [3, 2, 1, 0], T, 10),
                  put_hocket(b, frag2, [4, 0, 4, 0], T, 20), put_hocket(b, frag2, [1, 0, 1, 0], T, 31),
                  put_hocket(b, "D5:1 Bb4:1 A4:2", [0, 1, 0], T, 46), put_hocket(b, "A4:2 F#4:2", [1, 0], T, 61))
    for v, ln in lines.items():
        b.line(v, ln)
    _arp(b, "keysL1", place(T, (0, arp_line(_cut(OUTRO, 0, 70), n=3, lo="D4", hi="D5", extra=(12,), speed=8,
                                           inst="r04_arp", key="arpL"))))
    _arp(b, "keysR1", place(T, (0, arp_line(_cut(OUTRO, 0, 20), n=3, lo="Bb4", hi="Bb5", speed=8, shape="down",
                                           inst="r04_arpR", key="arpR"))))
    _arp(b, "padL1", arp_line(OUTRO, n=3, lo="D4", hi="D5", speed=16, shape="updown", inst="r04_arpC", key="arpC"))
    b.line("bass", place(T, (0, bass_blips(_cut(OUTRO, 0, 65))), (65, "D2:20")), inst="r04_bass")
    b.line("percL", place(T, (0, ticks("x...x.x...x...x.x..." * 8))), inst="r04_tickA")
    b.line("kick", place(T, (0, " ".join(["G4:0.5 r:2.5 G4:0.5 r:1.5"] * 10))), inst="r04_wood")
    b.line("bellR", place(T, (71, "D6:3"), (76, "A5:2"), (80, "D6:5")), inst="r04_farbell")
    mod = place(T, (71, "D7:3"), (76, "A6:2"), (80, "D7:5"))
    b.line("pluckR1", _merge_mod(lines.get("pluckR1", f"r:{T}"), mod))
    b.dyn(HK, (0, 11), (17, 9)).dyn("bellR", (14, 9), (17, 8)).dyn(["keysL1", "keysR1"], (0, 10), (14, 7))
    b.dyn("padL1", (0, 8), (17, 6)).dyn("bass", (0, 10), (17, 8)).dyn(["percL", "kick"], (0, 6), (9, 4))
    b.fcurve("sid1", (0, 100), (17, -200)).fcurve("sid5", (0, 0), (4, -150)).fcurve("sid8", (0, 0), (17, -150))


# ---------------------------------------------------------------------------------------------------------------------
# Jolly Old Saint Nicholas

def _jolly():
    # One bar of the old clock alone (tick, tock) and a real wood block: the 5/4 machine has stopped.
    b = P.block("w-jolly-in", 1, fpb=FPB4_J)
    b.line("percR", " ".join(["C3@r04_tick:1 C3@r04_tock:1"] * 2))
    b.dyn("percR", (0, 6))
    # SAMPLE HOOK: a real wood block on the first tick, alone.
    _sample(b, 0, "woodblock", 30)
    L1, L2, L4 = JOLLY_L1, JOLLY_L2, JOLLY_L4
    for k in (1, 2):
        b = P.block(f"w-jolly{k}", 16, fpb=FPB4_J)
        if k == 1:      # the toy piano sings; the secrets are whispered on the right
            b.line("pluckL2", place(64, (0, L1), (32, L1)), inst="r04_toy")
            b.line("keysR1", place(64, (16, L2), (48, L4)), inst="r04_whisper")
        else:           # the bassoon sings low, the toy piano answers above; the secrets again; the bassoon ends
            tail = "F3:1 /Bb3:1 C4:1 D4:0.5 /Bb3:4.5"
            b.line("wind", place(64, (0, _glide(octave(L1, -1))), (32, _glide(octave(L1, -1))), (56, tail)),
                   inst="r04_bassoon")
            b.line("pluckR2", TOY_CTR, inst="r04_toy")
            b.line("keysR1", place(64, (16, L2), (48, cut(L4, 8))), inst="r04_whisper")
        lines = [(0, J_L1, False), (16, J_L2, True), (32, J_L3, False), (48, J_L4, True)]
        bass = " ".join(walking(pr, 34, inst="r04_tiptoe", unit=1, approach=False,
                                pattern=("R", "-", "5", "-") if hush else ("R", "5", "R", "5")) for _, pr, hush in lines)
        b.line("bass", bass)
        b.line("keysL1", place(64, (0, stabs(J_L1, (1, 3), "D4", "Bb4", n=3, speed=1, length=F(1, 2), key="pz", inst="r04_pizz")),
                               (32, stabs(J_L3, (1, 3), "D4", "Bb4", n=3, speed=1, length=F(1, 2), key="pz", inst="r04_pizz"))))
        b.line("percR", " ".join(["C3@r04_tick:1 C3@r04_tock:1"] * 32))
        tune_role, other = ("pluckL2", None) if k == 1 else ("wind", "pluckR2")
        b.dyn(tune_role, (0, 11), (4, 11), (8, 11), (12, 11), (16, 11))
        b.dyn("keysR1", (4, 10), (8, 10), (12, 10), (16, 10))
        if other:
            b.dyn(other, (0, 8), (16, 8))
        b.dyn("bass", (0, 9), (4, 9), (5, 7), (8, 7), (9, 9), (12, 9), (13, 7), (16, 7))
        b.dyn("keysL1", (0, 6), (16, 6)).dyn("percR", (0, 5), (4, 5), (5, 3), (8, 3), (9, 5), (12, 5), (13, 3), (16, 3))
        if k == 2:
            b.tempo((15, FPB4_J + 4))


def _glide(line, min_leap=4):
    """A glide ("/") into every leap of at least `min_leap` semitones (the bassoon's comic portamento)."""
    out, prev = [], None
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        if n not in ("r", "~"):
            m = midi(n)
            if prev is not None and abs(m - prev) >= min_leap:
                n = "/" + n
            prev = m
        out.append(f"{n}:{d}")
    return " ".join(out)


def _sample(b, beat, name_, vol, note=None):
    """One sampler hit (optional enhancement; never a part)."""
    try:
        from digi import digi
    except ImportError:
        return
    digi(b, beat, name_, vol=vol, pan=8, note=note)


# ---------------------------------------------------------------------------------------------------------------------
# Local helpers

def _arp(b, role, line):
    """An arpeggio line, re-struck at every section boundary (each `seg` bars): the window renderer cannot verify
    an arpeggio that starts on the last beat of a section and is tied into the next one (2026-12-05)."""
    every = F(b.seg * BAR)
    out, pos = [], F(0)
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        end = pos + F(d)
        cut_at = (pos // every + 1) * every
        while n != "r" and cut_at < end:
            out.append(f"{n}:{cut_at - pos}")
            pos = cut_at
            cut_at += every
        out.append(f"{n}:{end - pos}")
        pos = end
    b.line(role, " ".join(out))


def _avoid(prog, lines):
    return sounding_per_chord(prog, [parse_line(a) for a in lines])


def _cut(text, a, e=None):
    """The part of a note string or progression from beat a to beat e (whole tokens only)."""
    out, pos = [], F(0)
    for tok in text.split():
        n, d = tok.rsplit(":", 1)
        d = F(d)
        if pos >= F(a) and (e is None or pos + d <= F(e)):
            out.append(tok)
        pos += d
    return " ".join(out)


def _phrases(line, cuts):
    """Split a line at the given beat positions (each a note boundary): the parts between the cuts."""
    out, pos, cur, k = [], F(0), [], 0
    cuts = [F(c) for c in cuts]
    for tok in line.split():
        if k < len(cuts) and pos >= cuts[k]:
            out.append(" ".join(cur))
            cur, k = [], k + 1
        cur.append(tok)
        pos += F(tok.rsplit(":", 1)[1])
    out.append(" ".join(cur))
    return out[1:] if out and not out[0] else out


def _merge_mod(line, mod):
    """The plink line of pluckR1 with the ring bell's silent modulator notes added where it rests."""
    notes = to_abs(parse_line(line))[0] + [(s, d, t + "@r04_mod") for s, d, t in to_abs(parse_line(mod))[0]]
    total = beats_of(line)
    return " ".join(f"{t}:{d}" for t, d in from_abs(notes, total))
