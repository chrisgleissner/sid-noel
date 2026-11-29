"""Region 5: Bells. Carol of the Bells (Shchedryk) ostinato in 3/4, from G minor into a bright B-flat major
reharmonisation, and Ding Dong Merrily on High (4/4).

Enters from Region 4's D7sus4 (dominant of G minor) and ends on Fm9 -> Bb13sus4 -> Bb13, the dominant of E-flat
where Region 6 begins."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS  # noqa: F401

# Material: public-domain melodies, quarter note = 1 beat.

# Shchedryk (Leontovich, 1916) / Carol of the Bells: the four-note ostinato, one 3/4 bar, and the upper voice that
# enters a third above it ("D C D Bb"). The bass descends G F Eb D under four statements.
OST = "Bb4:1 A4:0.5 Bb4:0.5 G4:1"
UPPER = "D5:1 C5:0.5 D5:0.5 Bb4:1"
OST_4 = "G2:3 F2:3 Eb2:3 D2:3"

# Ding Dong Merrily on High (Branle de l'Official, words Woodward 1924) in B-flat, 4/4.
# Verse line: "Ding dong! mer-ri-ly on high, in heav'n the bells are ring-ing"
DDV = "Bb4:1 Bb4:1 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 F4:2 F4:1 G4:1 Bb4:1 Bb4:1 A4:1 Bb4:1 Bb4:2 r:2"
# Refrain: "Glo-(melisma)-ri-a, Ho-san-na in ex-cel-sis!" (descending sequence, then the cadence)
DDR = ("F5:1.5 Eb5:0.5 D5:0.5 Eb5:0.5 F5:0.5 D5:0.5 Eb5:1.5 D5:0.5 C5:0.5 D5:0.5 Eb5:0.5 C5:0.5 "
       "D5:1.5 C5:0.5 Bb4:0.5 C5:0.5 D5:0.5 Bb4:0.5 C5:1.5 Bb4:0.5 A4:0.5 Bb4:0.5 C5:0.5 A4:0.5 "
       "Bb4:1 G4:1 F4:1 Bb4:1 C5:1 A4:1 Bb4:2")
DDV_PROG1 = "Bb69:2 Ebmaj9:2 F13sus4:2 F13:2 Gm7:2 Ebmaj9:2 Bb69:2 F13sus4:2"
DDV_PROG2 = "Bb69:2 Cm7:2 Dm7:2 Gm7:2 Ebmaj9:2 Cm7:2 Ebmaj9/F:2 F9:2"
DDR_PROG = "Bb69:2 Ebmaj9:2 Cm7:2 F9sus4:2 Gm7:2 Ebmaj9:2 Cm7:2 F9:2 Ebmaj9:2 Bbmaj9/D:2 F9:2 Bb69:2"
# Second statement: minor-third relations and slash chords, no chord with an A against the ostinato's B-flat.
DD2_V = ("Gm7:2 Ebmaj9:2 Cm7:2 F13sus4:2 Ebmaj9:2 Cm7:2 Bb69:2 Ebmaj9/F:2 "
         "Bb69/D:2 Ebmaj9:2 Bb69/F:2 Gm7:2 Ebmaj9:2 Gm7:2 Cm7:2 F13sus4:2")
DD2_R = "Bb69:2 Ebmaj9:2 Cm7:2 F9sus4:2 Gm7:2 Ebmaj9:2 Cm7:2 F9:2 Ebmaj9:2 Bb69/D:2 Ebmaj9/F:2 Bb69:2"

# Snow motif (Eb6 Bb5 C6 in D-flat) in B-flat, and in E-flat for the hand-over to Region 6.
SNOW_BB = "C6:0.5 G5:0.5 A5"
SNOW_EB = "F6:0.5 C6:0.5 D6"

INTRO_PROG = "Gm7:3 Gm7:3 Gm7/F:3 Ebmaj9:3 Gm7:3 Gm7/F:3 Ebmaj9:3 Gm7/D:3"
B1_PROG = ("Gm7:3 Gm7/F:3 Ebmaj9:3 Gm7/D:3 Gm7:3 Gm7/F:3 Ebmaj9:3 Gm7/D:3 "
           "Cm9:3 Gm7/Bb:3 Ebmaj9:3 Gm7/D:3 Cm9:3 F13sus4:3 Bb69:3 Gm7/D:3")
# The ostinato's B-flat, A and G heard as 5th, #11 and 3rd of E-flat (Lydian), 6/9 colours of B-flat, 7th, 13th
# and 5th of C minor (Dorian): the same four notes now sound bright.
B2_PROG = ("Ebmaj9:3 Bb69/D:3 Cm9:3 F13sus4:3 Ebmaj9:3 Bb69/D:3 Gm7:3 F13sus4:3 "
           "Ebmaj9:3 Bb6/D:3 Cm9:3 F9sus4:3 Ebmaj9/G:3 Bb69:3 Cm9:3 F13sus4:3")
INTERLUDE_PROG = "Bb69:4 Gm7:4 Ebmaj9:4 F13sus4:4 Bb69/D:4 Ebmaj9:4 Cm9:4 F13sus4:2 F13:2"
B3_PROG = ("Bb69:3 Ebmaj9:3 Cm9:3 F13sus4:3 Bb69/D:3 Ebmaj9:3 Gm7:3 F13sus4:3 "
           "Ebmaj9:3 Bb69/D:3 Cm9:3 Ebmaj9/F:3")
OUTRO_PROG = "Bb69:4 Gm7:4 Fm9:4 Bb13sus4:2 Bb13:2"
# "Ding dong, merrily on" fitted into two 3/4 bars, for answers in the bells sections.
DD_HEAD_34 = "Bb4:1 Bb4:1 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 F4:2"


def roots(prog):
    """Bass on the chord's bass note only (no fifths: a fifth A under the ostinato's B-flat would clash)."""
    return [("r", d) if s == "r" else (name(bass_of(s, 31)), d) for s, d in progression(prog)]


def rep(cell, n, tail=""):
    return " ".join([cell] * n) + (" " + tail if tail else "")


def build():
    global b
    # Intro: the snow motif, then the ostinato alone on the bells over a G minor pedal; shimmer and strings enter.
    b = P.block("b-intro", 8, meter="3/4", seg=4)
    arp_keys(b, "r:6 " + " ".join(INTRO_PROG.split()[2:]), lo="D4", hi="D5", n=3, speeds=(4, 3), against=[octave(OST, 1)])
    pads(b, "r:3 " + " ".join(INTRO_PROG.split()[1:]), lo="D3", hi="D4", against=[octave(OST, 1)])
    b.line("bellR", f"{SNOW_BB}:2 r:21")
    b.line("bellL", "r:3 " + rep(octave(OST, 1), 7), human=1)
    b.line("bass", "r:12 G2:3 F2:3 Eb2:3 D2:3")
    b.line("atmos", "r:6 D5:3 G4:3 D5:6 G4:3 D5:3")
    b.fcurve("sid1", (0, -300), (8, -50)).fcurve("sid5", (0, -250), (8, 50)).fcurve("sid8", (0, -300), (8, -50))
    b.dyn("bellR", (0, 8), (2, 7)).dyn("bellL", (1, 7), (8, 9)).dyn(["keysL1", "keysR1"], (2, 4), (8, 7))
    b.dyn(PADS, (1, 2), (8, 5)).dyn("bass", (4, 8), (8, 10)).dyn("atmos", (2, 3), (8, 5))

    # Carol of the Bells in G minor: the ostinato on the nylon guitar, the descending bass, the upper voice a
    # third above on the vibraphone from bar 9, the bells echoing the ostinato an octave higher.
    b = P.block("bells1", 16, meter="3/4", seg=4)
    up = "r:24 " + rep(UPPER, 8)
    arp_keys(b, B1_PROG, lo="D4", hi="Bb5", n=3, speeds=(3, 4), against=[OST, up])
    pads(b, B1_PROG, lo="D3", hi="D4", against=[OST])
    b.line("pluckL1", rep(OST, 16), human=1)
    b.line("bellL", rep(octave(OST, 1), 4) + " r:12 " + rep(octave(OST, 1), 4) + " r:12", human=1)
    b.line("vib", up, human=1)
    b.line("bass", rep(OST_4, 2) + " C2:3 Bb1:3 Eb2:3 D2:3 C2:3 F1:3 Bb1:3 D2:3")
    b.line("lead2", "r:30 F4:6 G4:6 F4:3 D4:3", human=1)
    b.fcurve("sid1", (0, -100), (8, 100), (16, 200)).fcurve("sid5", (0, -50), (12, 250), (16, 150))
    b.fcurve("sid8", (0, -100), (16, 200))
    b.dyn("pluckL1", (0, 9), (8, 10), (16, 11)).dyn("bellL", (0, 6), (16, 8)).dyn("vib", (8, 8), (16, 10))
    b.dyn(["keysL1", "keysR1"], (0, 5), (16, 8)).dyn(PADS, (0, 4), (8, 5), (16, 8)).dyn("bass", (0, 10), (16, 11))
    b.dyn("lead2", (10, 5), (14, 8), (16, 6))

    # The opening into major: the same ostinato over E-flat Lydian, B-flat 6/9, C Dorian; fast shimmering
    # arpeggios at two speeds, sparkle, the ostinato doubled by bells an octave up, the upper voice on the vib, then
    # the lead sings it augmented and rising; voice counter-melody from guide tones; soft shaker.
    b = P.block("bells2", 16, meter="3/4", seg=4)
    lead = "r:24 D5:3 C5:3 D5:3 Bb4:3 G5:3 F5:3 Eb5:3 D5:3"
    arp_keys(b, B2_PROG, speeds=(1, 2), against=[OST, lead])
    sparkle(b, B2_PROG, against=[octave(OST, 1)])
    pads(b, B2_PROG, lo="Eb3", hi="Eb4", against=[OST, lead])
    b.line("pluckL1", rep(OST, 16), human=1)
    b.line("bellL", rep(octave(OST, 1), 16), human=1)
    b.line("vib", rep(UPPER, 8) + " r:24", human=1)
    b.line("lead", lead, human=1)
    b.line("lead2", guide_line(B2_PROG, "Eb4", "C5", against=lead), human=1)
    b.line("bass", roots(B2_PROG))
    b.line("percR", "r:24 " + "z:0.5 r:0.5 z:0.5 z:0.5 r:0.5 z:0.5 " * 8, human=1)
    b.fcurve("sid1", (0, 150), (8, 300), (16, 100)).fcurve("sid5", (0, 200), (12, 400), (16, 100))
    b.fcurve("sid8", (0, 100), (12, 350), (16, 50))
    b.dyn(["keysL1", "keysR1"], (0, 8), (12, 10), (16, 8)).dyn(["keysL3", "keysR3"], (0, 4), (12, 7), (16, 4))
    b.dyn("pluckL1", (0, 9), (16, 8)).dyn("bellL", (0, 7), (12, 9), (16, 7)).dyn("vib", (0, 9), (8, 7))
    b.dyn("lead", (8, 10), (12, 12), (16, 9)).dyn("lead2", (0, 5), (8, 7), (12, 8), (16, 5))
    b.dyn(PADS, (0, 7), (12, 9), (16, 6)).dyn("bass", (0, 10), (16, 10)).dyn("percR", (8, 2), (12, 4), (16, 2))

    # Interlude in 4/4: the three-beat ostinato keeps running over four-beat bars (3 against 4) on the vib;
    # guitars, strings, then "Ding dong, merrily" announced on the bells.
    b = P.block("b-interlude", 8)
    arp_pair(b, INTERLUDE_PROG, pattern=(0, 2, 1, 3, 2, 1))
    pads(b, INTERLUDE_PROG, lo="F3", hi="F4", against=[rep(OST, 10, "r:2")])
    b.line("vib", rep(OST, 10, "r:2"), human=1)
    b.line("bellR", "r:24 Bb5:1 Bb5:1 C6:0.5 Bb5:0.5 A5:0.5 G5:0.5 F5:4", human=1)
    b.line("bass", roots(INTERLUDE_PROG))
    b.fcurve("sid8", (0, 50), (4, -150), (8, 50))
    b.dyn(["pluckL2", "pluckR1"], (0, 8), (4, 9), (8, 7)).dyn(PADS, (0, 5), (4, 4), (8, 7)).dyn("vib", (0, 8), (6, 9), (8, 7))
    b.dyn("bellR", (6, 8), (8, 9)).dyn("bass", (0, 9), (8, 10))

    # Ding Dong Merrily on High: verse on the voice, its repeat on the vib, the Gloria melisma on the lead (with its
    # ping-pong echoes), cross-rhythm guitars, soft brushes from the second line.
    dprog = DDV_PROG1 + " " + DDV_PROG2 + " " + DDR_PROG + " Gm7:4 F13sus4:4"
    dmel = DDV + " " + DDV + " " + DDR + " r:8"
    b = P.block("dingdong1", 16)
    arp_keys(b, dprog, against=[dmel])
    ostinato(b, dprog)
    pads(b, dprog, against=[dmel])
    b.line("lead2", DDV + " r:48", human=1)
    b.line("vib", "r:16 " + DDV + " r:32", human=1)
    b.line("lead", "r:32 " + DDR + " r:8", human=1)
    b.line("bellL", "r:12 F5:0.5 G5:0.5 Bb5:3 r:40 " + octave("Bb4:1 G4:1 F4:2", 1) + " r:4", human=1)
    b.line("bass", two_feel(dprog))
    b.line("percL", "r:16 " + "r:1 w:1 r:1 w:1 " * 12)
    b.fcurve("sid1", (0, 0), (8, 200), (16, 50)).fcurve("sid5", (0, 50), (12, 300), (16, 0)).fcurve("sid8", (0, -100), (12, 250), (16, 0))
    b.dyn("lead2", (0, 9), (2, 11), (4, 9)).dyn("vib", (4, 10), (8, 9)).dyn("lead", (8, 10), (11, 12), (14, 10))
    b.dyn(KEYS, (0, 7), (12, 9), (16, 7)).dyn(["pluckL1", "pluckR2"], (0, 5), (12, 8), (16, 5))
    b.dyn(PADS, (0, 4), (12, 8), (16, 5)).dyn("bass", (0, 10), (16, 11)).dyn("percL", (4, 2), (12, 4), (16, 2))

    # Ding Dong again, reharmonised, combined with the Carol of the Bells ostinato on the bells (3 against 4):
    # verse on the brass, its repeat on the reed, the Gloria on the lead doubled an octave down by the voice.
    dprog2 = DD2_V + " " + DD2_R + " Gm7:4 Ebmaj9/F:4"
    ost44 = rep(octave(OST, 1), 10, "r:2")
    b = P.block("dingdong2", 16)
    arp_keys(b, dprog2, speeds=(2, 3), against=[dmel, ost44 + " r:32"])
    sparkle(b, dprog2, against=[octave(dmel, 1)])
    arp_pair(b, dprog2)
    pads(b, dprog2, lo="Bb3", hi="Bb4", against=[dmel, ost44 + " r:32"])
    b.line("bellR", ost44 + " r:32", human=1)
    b.line("brass", octave(DDV, -1) + " r:48", human=1)
    b.line("wind", "r:16 " + DDV + " r:32", human=1)
    b.line("lead", "r:32 " + DDR + " r:8", human=1)
    b.line("lead2", "r:32 " + octave(DDR, -1) + " r:8", human=2)
    b.line("bass", two_feel(dprog2, approach=0.3))
    b.line("percL", "r:1 w:1 r:1 w:1 " * 16)
    b.line("percR", "r:32 " + "z:0.5 r:0.5 z:0.5 z:0.5 " * 16, human=1)
    b.fcurve("sid1", (0, 50), (12, 300), (16, 0)).fcurve("sid5", (0, 100), (12, 350), (16, 50)).fcurve("sid8", (0, 0), (12, 300), (16, 0))
    b.fcurve("sid6", (0, -50), (3, 200), (4, 0)).fcurve("sid2", (4, -50), (7, 200), (8, 0))
    b.dyn("brass", (0, 9), (2, 11), (4, 9)).dyn("wind", (4, 10), (6, 12), (8, 10)).dyn("lead", (8, 10), (11, 12), (14, 10))
    b.dyn("lead2", (8, 6), (11, 8), (14, 6)).dyn("bellR", (0, 6), (6, 8), (8, 6))
    b.dyn(["keysL1", "keysR1"], (0, 8), (12, 10), (16, 7)).dyn(["keysL3", "keysR3"], (0, 4), (12, 6), (16, 3))
    b.dyn(["pluckL2", "pluckR1"], (0, 6), (12, 9), (16, 6)).dyn(PADS, (0, 5), (12, 9), (16, 6))
    b.dyn("percL", (0, 2), (12, 4), (16, 2)).dyn("percR", (8, 2), (12, 4), (16, 2))

    # The bells in B-flat major: the ostinato as a glowing music box, "Ding dong, merrily" answering on the vib and
    # the voice, then thinning to the bells alone.
    b = P.block("bells3", 12, meter="3/4", seg=4)
    vibl = DD_HEAD_34 + " r:6 " + DD_HEAD_34 + " r:18"
    arp_keys(b, B3_PROG, lo="D4", hi="Bb5", n=3, speeds=(1, 2), against=[OST, vibl])
    sparkle(b, B3_PROG[:B3_PROG.index("Ebmaj9:3 Bb69/D:3 Cm9:3 Ebmaj9/F")] + "r:12", against=[octave(OST, 1)])
    pads(b, B3_PROG, lo="Eb3", hi="Eb4", against=[OST, vibl])
    b.line("pluckL1", rep(OST, 8, "r:12"), human=1)
    b.line("bellL", rep(octave(OST, 1), 12), human=1)
    b.line("vib", vibl, human=1)
    b.line("lead2", "r:6 " + octave(DD_HEAD_34, -1) + " r:6 " + octave(DD_HEAD_34, -1) + " r:12", human=1)
    b.line("bass", roots(B3_PROG))
    b.fcurve("sid1", (0, 150), (8, 0), (12, -200)).fcurve("sid5", (0, 200), (8, 50), (12, -150))
    b.fcurve("sid8", (0, 100), (8, 0), (12, -200))
    b.dyn(["keysL1", "keysR1"], (0, 8), (8, 7), (12, 5)).dyn(["keysL3", "keysR3"], (0, 5), (8, 3))
    b.dyn("pluckL1", (0, 9), (8, 7)).dyn("bellL", (0, 8), (8, 9), (12, 7)).dyn("vib", (0, 9), (6, 8))
    b.dyn("lead2", (2, 6), (8, 7)).dyn(PADS, (0, 7), (8, 6), (12, 4)).dyn("bass", (0, 10), (12, 8))

    # Outro: the ostinato's last statements, Fm9 -> Bb13sus4 -> Bb13 (dominant of E-flat), snow motif in E-flat.
    b = P.block("b-outro", 4)
    arp_keys(b, OUTRO_PROG, speeds=(3, 4), against=[rep(OST, 2, "r:10")])
    pads(b, OUTRO_PROG, against=[rep(OST, 2, "r:10")])
    b.line("vib", rep(OST, 2, "r:10"), human=1)
    b.line("bellR", f"r:14 {SNOW_EB}:1", human=1)
    b.line("bass", "Bb1:4 G1:4 F1:4 Bb1:4")
    b.fcurve("sid1", (0, 0), (4, -200)).fcurve("sid5", (0, 0), (4, -150)).fcurve("sid8", (0, 0), (4, -150))
    b.dyn(["keysL1", "keysR1"], (0, 7), (4, 6)).dyn(PADS, (0, 6), (4, 5)).dyn("vib", (0, 8), (2, 6))
    b.dyn("bellR", (3, 8), (4, 8)).dyn("bass", (0, 9), (4, 8))
