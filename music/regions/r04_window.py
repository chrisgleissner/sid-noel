"""Region 4: Window. A toy-shop waltz and a polka, B-flat major: the most "C64" region of the cycle.

Revision 5 (docs/briefs/recompose-traditional.md). We Wish You a Merry Christmas as a quick waltz at 125 BPM (24
frames per beat): a plucked chip bass on the downbeat, and on beats two and three the chords as classic fast SID
arpeggios (two frames per step) on soft square waves, left and right. The tune is a chip lead whose pulse width
breathes. The second time a xylophone adds a counter-melody and sleigh bells join. Jolly Old Saint Nicholas follows
as a polka in 4/4 at 107 BPM (28 frames per beat) with a walking bass, brushed snare and hi-hat made from noise,
and the tune answered by an alto voice; We Wish You returns once more with everything, slows down and lands on D7,
the dominant of Region 5's G minor.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, counter_line, split_at  # noqa: F401
from instruments import inst, pwm, fenv, vib, strike
from trad import bass_pattern, afterbeats, chorale, drums

FPB4 = 24
FPB4_J = 28

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in B-flat, quarter note = 1 beat.

# We Wish You a Merry Christmas (English West Country), 3/4. A pickup bar, the verse, the refrain, the verse.
WISH = ("Bb4:1 Bb4:0.5 C5:0.5 Bb4:0.5 A4:0.5 G4:1 G4:1 G4:1 C5:1 C5:0.5 D5:0.5 C5:0.5 Bb4:0.5 A4:1 A4:1 A4:1 "
        "D5:1 D5:0.5 Eb5:0.5 D5:0.5 C5:0.5 Bb4:1 G4:1 F4:0.5 F4:0.5 G4:1 C5:1 A4:1")      # 7 bars + the last
TIDINGS = ("Bb4:1 Bb4:1 Bb4:1 A4:2 A4:1 Bb4:1 A4:1 G4:1 F4:2 F4:1 D5:1 C5:1 Bb4:1 F5:1 F4:1 F4:0.5 F4:0.5 "
           "G4:1 C5:1 A4:1")                                                               # 7 bars + the last
SONG = ("r:2 F4:1 " + WISH + " Bb4:2 F4:1 " + TIDINGS + " Bb4:2 F4:1 " + WISH + " Bb4:3")    # 25 bars
W_PROG = "Bb:3 Eb:3 C7:3 F:3 D7:3 Gm:3 Eb:1 F7:2 Bb:3"
T_PROG = "Bb:3 F:3 Gm:2 C7:1 F:3 Gm:1 F:1 Bb:1 Bb/F:3 Eb:1 F7:2 Bb:3"
SONG_PROG = "F7:3 " + W_PROG + " " + T_PROG + " " + W_PROG

# Jolly Old Saint Nicholas (American, 19th century), 4/4, 16 bars.
JOLLY_L1 = "D5:1 D5:1 D5:1 D5:1 C5:1 C5:0.5 C5:2.5 Bb4:1 Bb4:1 Bb4:1 Bb4:0.5 D5:4.5"
JOLLY_L2 = "G4:1 G4:1 G4:1 G4:1 F4:1 F4:0.5 Bb4:2.5 F4:1 Bb4:1 C5:1 D5:0.5 C5:4.5"
JOLLY_L4 = "G4:1 G4:1 G4:1 G4:1 F4:1 F4:0.5 Bb4:2.5 F4:1 Bb4:1 C5:1 D5:0.5 Bb4:4.5"
JOLLY = " ".join([JOLLY_L1, JOLLY_L2, JOLLY_L1, JOLLY_L4])
J1 = "Bb:4 F7:4 Bb:2 Gm:2 Gm:2 D7:2"
J2 = "Gm:4 F7:1.5 Bb:2.5 Bb:2 F:2 F7:4"
J4 = "Gm:4 F7:1.5 Bb:2.5 Bb:2 F7:1.5 Bb:0.5 Bb:4"
JOLLY_PROG = " ".join([J1, J2, J1, J4])

INTRO = "Bb:3 Gm:3 Cm7:3 F7:3"
LINK = "Bb:4 Gm7:4 Cm7:4 F7:4"                 # 4/4, into the polka
CODA = "Eb:3 Ebm:3 Bb/F:3 G7:3 Cm7:3 Gm/Bb:3 D7sus4:3 D7:3"

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Chip lead: a pulse whose width breathes between 0.36 and 0.5, a quick vibrato that waits on held notes.
    "r04_chip": inst("pulse", [1, 6, 11, 7], pulse=pwm(0.36, 0.5, 60), vibrato=vib(0.08, 6.0, 18, 20)),
    # Chip bass: a plucked square through the SID 4 low-pass.
    "r04_bass": inst("pulse", [0, 7, 8, 6], pw=0.5, filt=fenv("500Hz", 6, "lowpass")),
    # After-beat chords: soft squares, short, as two-frame arpeggios (on the unfiltered SIDs 2 and 6, quiet).
    "r04_arp": inst("pulse", [0, 6, 2, 6], pw=0.5),
    # Xylophone: a struck triangle.
    "r04_xylo": inst("triangle", [0, 7, 0, 7], table=strike("tri", 12, 1)),
    # Alto answer in the polka: a hollow square with a soft attack.
    "r04_alto": inst("pulse", [2, 6, 10, 7], pw=0.5),
    # Noise percussion: brushed snare, closed hi-hat, sleigh bells.
    "r04_snare": inst("noise", [1, 6, 0, 5], table=[{"wave": "noise", "note": "C6"}]),
    "r04_hat": inst("noise", [1, 2, 0, 2], table=[{"wave": "noise", "note": "C7"}]),
    "r04_bells": inst("noise", [1, 4, 0, 4], table=[{"wave": "noise", "note": "A6"}]),
})


def _oompah(b, prog, bar=3, on=(1, 2)):
    b.line("bass", bass_pattern(prog, 34, ("R", "-", "-", "5", "-", "-") if bar == 3 else ("R", "-", "5", "-"), 1,
                                inst="r04_bass"))
    b.line("pluckL1", afterbeats(prog, on, "D4", "Bb4", length=F(1, 2), speed=2, key="aL", inst="r04_arp", bar=bar))
    b.line("pluckR1", afterbeats(prog, on, "F4", "D5", length=F(1, 2), speed=2, key="aR", inst="r04_arp", bar=bar))


def build():
    # Intro, 4 bars: the waltz accompaniment alone.
    b = P.block("w-intro", 4, meter="3/4", fpb=FPB4)
    _oompah(b, INTRO)
    b.dyn("bass", (0, 9)).dyn(["pluckL1", "pluckR1"], (0, 6), (4, 7))

    # We Wish You 1, 25 bars: chip lead.
    b = P.block("w-wish1", 25, meter="3/4", fpb=FPB4)
    b.line("lead", with_inst(SONG, "r04_chip"))
    _oompah(b, SONG_PROG)
    b.dyn("lead", (0, 11), (9, 12), (17, 12), (25, 11)).dyn("bass", (0, 10)).dyn(["pluckL1", "pluckR1"], (0, 7))
    b.tempo((24, 28))

    # We Wish You 2, 25 bars: xylophone counter-melody, sleigh bells.
    b = P.block("w-wish2", 25, meter="3/4", fpb=FPB4)
    b.line("lead", with_inst(SONG, "r04_chip"))
    cm = counter_line(SONG_PROG, "D5", "Bb5", against=[SONG], rhythm=[[1, 1, 1], [2, 1], [1, 2]], start="F5",
                      inst="r04_xylo")
    b.line("pluckR2", place(75, (3, split_at(cm, 3)[1])))
    _oompah(b, SONG_PROG)
    b.line("percR", drums("x.x.x.", 75, note="A6", unit=F(1, 2)), inst="r04_bells")
    b.dyn("lead", (0, 11), (17, 12), (25, 11)).dyn("pluckR2", (0, 8), (17, 10), (25, 8)).dyn("bass", (0, 10))
    b.dyn(["pluckL1", "pluckR1"], (0, 7)).dyn("percR", (0, 5), (25, 5))
    b.tempo((24, 28))

    # Link, 4 bars of 4/4: the polka bass starts.
    b = P.block("w-link", 4, fpb=FPB4_J)
    _oompah(b, LINK, bar=4, on=(1, 3))
    b.line("percL", drums("....x.......x...", 16, note="C6"), inst="r04_snare")
    b.dyn("bass", (0, 10)).dyn(["pluckL1", "pluckR1"], (0, 6)).dyn("percL", (0, 5), (4, 7))

    # Jolly Old Saint Nicholas, 16 bars twice: the tune, the alto answers in the long notes; snare and hat.
    for k in (1, 2):
        b = P.block(f"w-jolly{k}", 16, fpb=FPB4_J)
        b.line("lead", with_inst(JOLLY, "r04_chip"))
        alto = chorale(JOLLY_PROG, 1, "F4", "C5", key=f"alto{k}", avoid=[JOLLY],
                       rhythm=[[1, 1, 1, 1]] if k == 2 else None)[0]
        if k == 1:
            # first time: the alto only in the held notes at the ends of the lines (beats 11.5-16 of each line)
            alto = place(64, *[(16 * j + 12, cut(split_at(alto, 16 * j + 12)[1], 4)) for j in range(4)])
        b.line("lead2", with_inst(alto, "r04_alto"))
        b.line("bass", bass_pattern(JOLLY_PROG, 34, ("R", "3", "5", "3"), 1, inst="r04_bass"))
        b.line("pluckL1", afterbeats(JOLLY_PROG, (1, 3), "D4", "Bb4", length=F(1, 2), speed=2, key="aL",
                                     inst="r04_arp", bar=4))
        b.line("pluckR1", afterbeats(JOLLY_PROG, (1, 3), "F4", "D5", length=F(1, 2), speed=2, key="aR",
                                     inst="r04_arp", bar=4))
        b.line("percL", drums("....x.......x...", 64, note="C6"), inst="r04_snare")
        b.line("percR", drums("..x...x...x...x.", 64, note="C7"), inst="r04_hat")
        b.dyn("lead", (0, 11), (8, 12), (16, 11)).dyn("lead2", (0, 8 + k), (16, 8 + k)).dyn("bass", (0, 10))
        b.dyn(["pluckL1", "pluckR1"], (0, 6)).dyn("percL", (0, 6)).dyn("percR", (0, 4))
        if k == 2:
            b.tempo((15, 32))

    # We Wish You 3, 25 bars: back to 3/4, everything; then the coda slows into D7.
    b = P.block("w-wish3", 25, meter="3/4", fpb=FPB4)
    b.line("lead", with_inst(SONG, "r04_chip"))
    cm = counter_line(SONG_PROG, "D5", "Bb5", against=[SONG], rhythm=[[1, 1, 1], [2, 1], [3]], start="D5",
                      inst="r04_xylo")
    b.line("pluckR2", cm)
    alto = chorale(SONG_PROG, 1, "D4", "Bb4", key="alto3", avoid=[SONG, cm])[0]
    b.line("lead2", with_inst(alto, "r04_alto"))
    _oompah(b, SONG_PROG)
    b.line("percR", drums("x.x.x.", 75, note="A6", unit=F(1, 2)), inst="r04_bells")
    b.dyn("lead", (0, 12), (17, 13), (25, 12)).dyn("pluckR2", (0, 9)).dyn("lead2", (0, 8)).dyn("bass", (0, 11))
    b.dyn(["pluckL1", "pluckR1"], (0, 7)).dyn("percR", (0, 5), (20, 6), (25, 4))
    b.tempo((23, 28), (24, 32))

    b = P.block("w-coda", 8, meter="3/4", fpb=FPB4)
    b.line("lead", "Bb4:3 Bb4:3 D5:3 D5:3 Eb5:3 D5:3 C5:3 A4:3", inst="r04_chip")
    _oompah(b, CODA)
    b.dyn("lead", (0, 10), (8, 8)).dyn("bass", (0, 10), (8, 8)).dyn(["pluckL1", "pluckR1"], (0, 6), (8, 5))
    b.tempo((4, 28), (5, 32), (6, 36), (7, 40))
