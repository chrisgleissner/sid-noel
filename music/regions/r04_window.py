"""Region 4: Window. We Wish You a Merry Christmas (3/4) and Jolly Old St Nicholas (4/4), B-flat major.

Enters from Region 3's dominant (F13sus4 -> F13 -> Bbmaj9) and ends on D9sus4 -> D7sus4, the dominant of G minor
where Region 5 begins with the Carol of the Bells ostinato."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS  # noqa: F401

# Material: public-domain melodies in B-flat, quarter note = 1 beat.

# We Wish You a Merry Christmas (English traditional), first strain, 3/4 with a one-beat pickup.
# "We | wish you a mer-ry | Christ-mas, we | wish you a mer-ry | Christ-mas, we | wish you a mer-ry |
#  Christ-mas and a | hap-py new | year."  Pickup bar + 8 bars = 27 beats.
WISH = ("r:2 F4:1 Bb4:1 Bb4:0.5 C5:0.5 Bb4:0.5 A4:0.5 G4:1 G4:1 G4:1 C5:1 C5:0.5 D5:0.5 C5:0.5 Bb4:0.5 "
        "A4:1 F4:1 F4:1 D5:1 D5:0.5 Eb5:0.5 D5:0.5 C5:0.5 Bb4:1 G4:1 F4:0.5 F4:0.5 G4:1 C5:1 A4:1 Bb4:3")
WISH_A, WISH_B = split_at(WISH, 15)  # "...merry Christmas, we" | "wish you a merry Christmas and a happy new year"
WISH_PROG = ("F9sus4:3 Bb69:3 Ebmaj7#11:3 Cm7:3 F9:3 Bbmaj9/D:3 Gm9:3 Cm7:2 F9:1 Bb69:3")
# Second statement, reharmonised: chromatic Em7b5 (Lydian colour), Dm9 for the dominant, Ebmaj9 under "Christmas and a".
WISH_PROG2 = ("Ebmaj9/F:3 Bb69:3 Em7b5:3 Ebmaj9:3 Dm9:3 Gm7:3 Ebmaj9:3 Cm7:2 F13:1 Bb69:3")

# Jolly Old Saint Nicholas (American, 19th century), 4/4, 16 bars.
JOLLY_L1 = "D5:1 D5:1 D5:1 D5:1 C5:1 C5:1 C5:2 Bb4:1 Bb4:1 Bb4:1 Bb4:1 D5:4"   # Jolly old Saint Nicholas ...
JOLLY_L2 = "G5:1 G5:1 G5:1 G5:1 F5:1 F5:1 F5:2 C5:1 C5:1 D5:1 C5:1 F5:4"      # Don't you tell a single soul ...
JOLLY_L4 = "G5:1 G5:1 G5:1 G5:1 F5:1 F5:1 F5:2 C5:1 C5:1 D5:1 C5:1 Bb4:4"     # ... tell me if you can.
JOLLY = " ".join([JOLLY_L1, JOLLY_L2, JOLLY_L1, JOLLY_L4])
JOLLY_A, JOLLY_B = split_at(JOLLY, 32)
JOLLY_PROG = ("Bbmaj9:4 F9sus4:4 Gm9:2 Ebmaj9:2 Bbmaj9/D:2 Bb13:2 "
              "Ebmaj9:4 Dm9:4 Gm9:2 C9:2 F9sus4:2 F13:2 "
              "Bbmaj9:2 Dm7:2 Cm9:2 F9sus4:2 Gm9:2 Ebmaj9:2 Bbmaj9/D:2 Bb13:2 "
              "Ebmaj9:2 Edim7:2 Dm9:2 Gm9:2 Cm9:2 F13:2 Bb69:4")
# Second statement: descending bass, borrowed Ebm6 (iv minor), Dbmaj7#11 (bVI) before the half cadence.
JOLLY_PROG2 = ("Bbmaj9:2 Dm7/A:2 Cm7/G:2 F9sus4:2 Ebmaj9:2 Ebm6:2 Dm7:2 Bb9:2 "
               "Ebmaj9:2 Cm7:2 Dm7:2 Dbmaj7#11:2 Cm7:2 F9:2 Cm7/F:2 F9:2 "
               "Gm7:2 Gm7/F:2 Ebmaj9:2 F9sus4:2 Gm7:2 Cm7:2 Bbmaj9/D:2 Bb9:2 "
               "Ebmaj9:2 Cm7:2 Bbmaj9/F:2 Gm7:2 F9sus4:2 F9:2 Bb69:2 F9sus4:2")

# Jingle Bells head in B-flat (the cycle's recurring answer).
JB_HEAD = "D5:1 D5:1 D5:2 D5:1 D5:1 D5:2 D5:1 F5:1 Bb4:1.5 C5:0.5 D5:4"
# Snow motif (Eb6 Bb5 C6 in D-flat) transposed to B-flat.
SNOW = "C6:0.5 G5:0.5 A5"

INTRO_PROG = "F13sus4:4 F13:4 Bbmaj9:4 Ebmaj7#11/Bb:4 Gm9:4 F13sus4:4"
INTERLUDE_PROG = "Gm9:4 Ebmaj9:4 Cm9:4 F13sus4:4 Bb69:4 Gm9:4 Ebmaj7#11:4 Dm7:2 Gm9:2 Cm9:4 F13sus4:2 F13:2"
OUTRO_PROG = "Bbmaj9:4 Gm9:4 Ebmaj9:4 F13sus4:4 Bbmaj9/D:4 Cm9:4 Ebmaj7#11:4 D9sus4:2 D7sus4:2"


def build():
    global b
    # Intro: Region 3's dominant resolves into B-flat; snow motif, then a far-away "We wish you a merry" on the vib.
    b = P.block("w-intro", 6)
    arp_keys(b, INTRO_PROG, speeds=(3, 4))
    pads(b, "r:4 " + " ".join(INTRO_PROG.split()[1:]))
    b.line("bellR", f"r:9 {SNOW}:6 r:8", human=1)
    b.line("vib", "r:17 F5:1 Bb5:1 Bb5:0.5 C6:0.5 Bb5:0.5 A5:0.5 G5:3", human=1)
    b.line("bass", "F2:4 F2:4 Bb1:4 Bb1:4 G1:4 F1:4")
    b.line("atmos", "r:8 D5:8 G4:8")
    b.fcurve("sid1", (0, -250), (6, -50)).fcurve("sid5", (0, -200), (4, 150), (6, 0)).fcurve("sid8", (0, -300), (6, 0))
    b.dyn(KEYS, (0, 5), (6, 8)).dyn(PADS, (1, 2), (6, 6)).dyn("bass", (0, 7), (6, 9)).dyn("atmos", (2, 3), (6, 5))
    b.dyn("vib", (4, 6), (6, 7))

    # We Wish You a Merry Christmas, first statement: the melody on the reed, guitars sharing a broken chord, thin.
    wprog = "Bb69:3 Ebmaj9/Bb:3 " + WISH_PROG + " Bb69:3"
    wmel = "r:6 " + WISH + " r:3"
    b = P.block("wish1", 12, meter="3/4", seg=4)
    arp_pair(b, wprog)
    arp_keys(b, wprog, lo="D4", hi="Bb5", n=3, speeds=(4, 3), against=[wmel])
    pads(b, wprog, lo="F3", hi="F4", against=[wmel])
    b.line("wind", wmel, human=1)
    b.line("bass", two_feel(wprog, meter=3))
    b.line("bellL", "r:33 D6:0.5 C6:0.5 Bb5:2", human=1)
    b.fcurve("sid1", (0, -150), (8, 150), (12, -50)).fcurve("sid5", (0, -100), (10, 200), (12, 0))
    b.fcurve("sid8", (0, -150), (9, 200), (12, 0)).fcurve("sid2", (0, -50), (8, 150), (12, 0))
    b.dyn("wind", (0, 8), (2, 9), (6, 11), (10, 9), (12, 8)).dyn(["pluckL2", "pluckR1"], (0, 6), (8, 9), (12, 7))
    b.dyn(["keysL1", "keysR1"], (0, 5), (8, 7), (12, 6)).dyn(PADS, (0, 3), (8, 7), (12, 5)).dyn("bass", (0, 9), (12, 10))

    # Second statement, reharmonised: melody passed from the brass to the lead, voice counter-melody, cross rhythm.
    wprog2 = "Bbmaj9:3 Gm9:3 " + WISH_PROG2 + " Ebmaj9/F:3"
    wmel2 = "r:6 " + WISH + " r:3"
    b = P.block("wish2", 12, meter="3/4", seg=4)
    arp_keys(b, wprog2, speeds=(2, 3), against=[wmel2])
    sparkle(b, wprog2, against=[wmel2])
    ostinato(b, wprog2)
    pads(b, wprog2, lo="F3", hi="F4", against=[wmel2])
    b.line("brass", "r:6 " + WISH_A + " r:15", human=1)
    b.line("lead", "r:21 " + WISH_B + " r:3", human=1)
    b.line("lead2", guide_line(wprog2, "Bb3", "G4", against=wmel2), human=1)
    b.line("bass", two_feel(wprog2, meter=3))
    b.line("percL", "r:1 w:1 w:1 " * 12)
    b.fcurve("sid1", (0, 0), (8, 250), (12, 50)).fcurve("sid5", (0, 50), (9, 300), (12, 0))
    b.fcurve("sid8", (0, -50), (9, 250), (12, 0)).fcurve("sid6", (0, -50), (5, 200), (7, 0))
    b.dyn("brass", (0, 9), (4, 11), (7, 9)).dyn("lead", (7, 10), (10, 12), (12, 9)).dyn("lead2", (0, 5), (9, 8), (12, 5))
    b.dyn(["keysL1", "keysR1"], (0, 7), (9, 9), (12, 7)).dyn(["keysL3", "keysR3"], (0, 3), (9, 6), (12, 4))
    b.dyn(["pluckL1", "pluckR2"], (0, 5), (9, 8), (12, 6)).dyn(PADS, (0, 4), (9, 8), (12, 6)).dyn("percL", (0, 2), (9, 4), (12, 2))

    # Interlude in 4/4: space, guitars and strings; Jingle Bells on the vib; the Jolly head foreshadowed on the bells.
    b = P.block("w-interlude", 10)
    arp_pair(b, INTERLUDE_PROG, pattern=(0, 3, 1, 2, 3, 1))
    arp_keys(b, INTERLUDE_PROG, lo="F4", hi="C6", n=3, speeds=(3, 4), against=["r:8 " + JB_HEAD + " r:16"])
    pads(b, INTERLUDE_PROG, lo="G3", hi="G4")
    b.line("vib", "r:8 " + JB_HEAD + " r:16", human=1)
    b.line("bellL", "r:32 D6:1 D6:1 D6:1 D6:1 C6:1 C6:1 C6:2", human=1)
    b.line("lead2", "r:16 F4:4 D4:4 G4:6 A4:2 G4:4 r:4", human=1)
    b.line("bass", two_feel(INTERLUDE_PROG, approach=0.6))
    b.fcurve("sid1", (0, -100), (6, 150), (10, 0)).fcurve("sid5", (0, -50), (8, 250), (10, 50)).fcurve("sid8", (0, -200), (6, 150), (10, 0))
    b.dyn(["pluckL2", "pluckR1"], (0, 8), (6, 9), (10, 7)).dyn(["keysL1", "keysR1"], (0, 4), (6, 7), (10, 6))
    b.dyn(PADS, (0, 6), (6, 4), (10, 7)).dyn("vib", (2, 8), (6, 9)).dyn("lead2", (4, 5), (7, 8), (10, 5))
    b.dyn("bellL", (8, 7), (10, 9)).dyn("bass", (0, 9), (10, 10))

    # Jolly Old Saint Nicholas: first half on the vibraphone, second half on the lead; voice counter-melody,
    # dotted-eighth guitar cross rhythm, sparkle layer, soft shaker.
    b = P.block("jolly1", 16)
    arp_keys(b, JOLLY_PROG, against=[JOLLY])
    ostinato(b, JOLLY_PROG)
    pads(b, JOLLY_PROG, against=[JOLLY])
    b.line("vib", JOLLY_A + " r:32", human=1)
    b.line("lead", "r:32 " + JOLLY_B, human=1)
    b.line("lead2", guide_line(JOLLY_PROG, "Bb3", "G4", against=JOLLY), human=1)
    b.line("bass", two_feel(JOLLY_PROG))
    b.line("percR", "r:32 " + "z:0.5 z:0.5 r:0.5 z:0.5 " * 16, human=1)
    b.fcurve("sid1", (0, 0), (8, 200), (16, 50)).fcurve("sid5", (0, 50), (12, 300), (16, 0)).fcurve("sid8", (0, -100), (12, 250), (16, 0))
    b.dyn("vib", (0, 10), (4, 11), (8, 10)).dyn("lead", (8, 10), (12, 12), (16, 10)).dyn("lead2", (0, 5), (12, 8), (16, 6))
    b.dyn(KEYS, (0, 7), (12, 9), (16, 8)).dyn(["pluckL1", "pluckR2"], (0, 5), (12, 8), (16, 6))
    b.dyn(PADS, (0, 4), (12, 8), (16, 6)).dyn("bass", (0, 10), (16, 11)).dyn("percR", (8, 2), (12, 4), (16, 3))

    # Second Jolly, reharmonised: reed and brass share the tune (an octave lower), bells answer in the long notes.
    jl = octave(JOLLY, -1)
    ja, jb = split_at(jl, 32)
    b = P.block("jolly2", 16)
    arp_keys(b, JOLLY_PROG2, speeds=(2, 3), against=[jl])
    sparkle(b, JOLLY_PROG2, against=[jl])
    arp_pair(b, JOLLY_PROG2)
    pads(b, JOLLY_PROG2, lo="Bb3", hi="Bb4", against=[jl])
    b.line("wind", ja + " r:32", human=1)
    b.line("brass", "r:32 " + jb, human=1)
    # answers in the melody's long notes: Jingle Bells head fragments and the We Wish pickup figure
    b.line("bellL", "r:12 F5:1 F5:1 F5:2 r:12 C6:0.5 Bb5:0.5 A5:1 F5:2 r:12 D6:1 D6:1 D6:2 r:12 F5:0.5 G5:0.5 Bb5:3",
           human=1)
    b.line("lead2", guide_line(JOLLY_PROG2, "C4", "Bb4", against=jl), human=1)
    b.line("bass", two_feel(JOLLY_PROG2, approach=0.3))
    b.line("percL", "r:1 w:1 r:1 w:1 " * 16)
    b.line("percR", "z:0.5 r:0.5 z:0.5 z:0.5 " * 32)
    b.fcurve("sid1", (0, 50), (12, 300), (16, 0)).fcurve("sid5", (0, 100), (12, 350), (16, 50)).fcurve("sid8", (0, 0), (12, 300), (16, 0))
    b.fcurve("sid2", (0, 0), (8, 200), (9, 0)).fcurve("sid6", (8, -50), (13, 200), (16, 0))
    b.dyn("wind", (0, 10), (6, 12), (8, 10)).dyn("brass", (8, 10), (13, 12), (16, 9)).dyn("lead2", (0, 4), (12, 7), (16, 5))
    b.dyn(["keysL1", "keysR1"], (0, 8), (12, 10), (16, 8)).dyn(["keysL3", "keysR3"], (0, 4), (12, 6), (16, 4))
    b.dyn(["pluckL2", "pluckR1"], (0, 6), (12, 9), (16, 6)).dyn(PADS, (0, 5), (12, 9), (16, 6)).dyn("bellL", (0, 7), (16, 8))
    b.dyn("percL", (0, 2), (12, 4), (16, 2)).dyn("percR", (0, 2), (12, 4), (16, 2))

    # We Wish, third statement: first half a music box (bells in octaves, no bass), second half the lead in full.
    wprog3 = "Bbmaj9:3 " + WISH_PROG + " Ebmaj9:3 Bbmaj9:3"
    wmel3 = "r:3 " + WISH + " r:6"
    b = P.block("wish3", 12, meter="3/4", seg=4)
    arp_keys(b, wprog3, lo="D4", hi="Bb5", n=3, speeds=(1, 2), against=[octave(wmel3, 1)])
    pads(b, wprog3, lo="F3", hi="F4", against=[wmel3])
    b.line("bellL", "r:3 " + octave(WISH_A, 1) + " r:18", human=1)
    b.line("bellR", "r:3 " + WISH_A + " r:18", human=1)
    b.line("lead", "r:18 " + WISH_B + " r:6", human=1)
    b.line("lead2", "r:18 " + octave(WISH_B, -1) + " r:6", human=2)
    b.line("bass", [("r", F(18))] + two_feel("Bbmaj9/D:3 Gm9:3 Cm7:2 F9:1 Bbmaj9:3 Ebmaj9:3 Bbmaj9:3", meter=3))
    b.fcurve("sid1", (0, -200), (6, 0), (10, 250), (12, 0)).fcurve("sid5", (0, -150), (6, 50), (10, 300), (12, 0))
    b.fcurve("sid8", (0, -250), (6, 0), (10, 250), (12, 0))
    b.dyn(["bellL", "bellR"], (0, 9), (6, 8)).dyn("lead", (6, 10), (9, 12), (12, 9)).dyn("lead2", (6, 6), (12, 5))
    b.dyn(["keysL1", "keysR1"], (0, 5), (6, 7), (10, 9), (12, 7)).dyn(PADS, (0, 2), (6, 5), (10, 8), (12, 6))
    b.dyn("bass", (6, 9), (12, 10))

    # Outro: both carols combined; Jolly on the vib, the We Wish head on the bells, Jolly line 2 on the voice, snow
    # motif, then the pivot D9sus4 -> D7sus4 (dominant of G minor) into Region 5.
    b = P.block("w-outro", 8)
    arp_keys(b, OUTRO_PROG, speeds=(3, 4))
    arp_pair(b, OUTRO_PROG, pattern=(0, 2, 1, 3, 1, 2))
    pads(b, OUTRO_PROG)
    b.line("vib", "D5:1 D5:1 D5:1 D5:1 C5:1 C5:1 C5:2 r:24", human=1)
    b.line("bellL", "r:8 F5:1 Bb5:1 Bb5:0.5 C6:0.5 Bb5:0.5 A5:0.5 G5:4 r:16", human=1)
    b.line("lead2", "r:16 G4:1 G4:1 G4:1 G4:1 F4:1 F4:1 F4:2 r:8", human=1)
    b.line("bellR", f"r:24 {SNOW}:7", human=1)
    b.line("bass", two_feel(OUTRO_PROG[:-len(" D9sus4:2 D7sus4:2")], approach=0.3) + [("D2", F(4))])
    b.fcurve("sid1", (0, 0), (8, -250)).fcurve("sid5", (0, 50), (8, -200)).fcurve("sid8", (0, 50), (6, -100), (8, -250))
    b.dyn(["keysL1", "keysR1"], (0, 7), (8, 5)).dyn(["pluckL2", "pluckR1"], (0, 7), (8, 4)).dyn(PADS, (0, 6), (8, 4))
    b.dyn("vib", (0, 8), (2, 7)).dyn("bellL", (2, 8), (4, 7)).dyn("lead2", (4, 7), (6, 6)).dyn("bellR", (6, 8), (8, 7))
    b.dyn("bass", (0, 9), (8, 8))
