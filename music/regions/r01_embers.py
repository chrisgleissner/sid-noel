"""Region 1: Embers. Music-box Jingle Bells, Jingle Bells as a slow ballad, Deck the Halls (D-flat)."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS  # noqa: F401

# Material: public-domain Christmas melodies in D-flat, quarter note = 1 beat (68 BPM: calm, ballad feel).

# Jingle Bells (Pierpont, 1857), chorus.
JB = ("F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4 "
      "Gb5:1 Gb5:1 Gb5:1.5 Gb5:0.5 Gb5:1 F5:1 F5:1 F5:0.5 F5:0.5 F5:1 Eb5:1 Eb5:1 F5:1 Eb5:2 Ab5:2 "
      "F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4 "
      "Gb5:1 Gb5:1 Gb5:1 Gb5:1 Gb5:1 F5:1 F5:1 F5:0.5 F5:0.5 Ab5:1 Ab5:1 Gb5:1 Eb5:1 Db5:4")
JB_A, JB_B = split_at(JB, 32)
JB_PROG = ("Dbmaj9:4 Bbm9:4 Gbmaj9:2 Ab13sus4:2 Dbmaj9:2 Db9:2 Gbmaj9:4 Ebm9:4 Dbmaj9/F:2 Eb9:2 Ab13sus4:2 Ab13:2 "
           "Dbmaj9:4 Fm7:2 Bbm9:2 Gbmaj9:2 Ab13sus4:2 Dbmaj9/F:2 Bbm9:2 Gbmaj7#11:4 Ebm9:2 Fm7:2 "
           "Gbmaj9/Ab:2 Ab13:2 Dbmaj9:4")


# Deck the Halls (Welsh traditional).
DECK = ("Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Eb4:0.5 F4:0.5 Gb4:0.5 Eb4:0.5 F4:1.5 Eb4:0.5 "
        "Db4:1 C4:1 Db4:2 "
        "Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Eb4:0.5 F4:0.5 Gb4:0.5 Eb4:0.5 F4:1.5 Eb4:0.5 "
        "Db4:1 C4:1 Db4:2 "
        "Eb4:1.5 F4:0.5 Gb4:1 Eb4:1 F4:1.5 Gb4:0.5 Ab4:1 Eb4:1 F4:0.5 G4:0.5 Ab4:1 Bb4:0.5 C5:0.5 Db5:1 "
        "C5:1 Bb4:1 Ab4:2 "
        "Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Bb4:0.5 Bb4:0.5 Bb4:0.5 Bb4:0.5 Ab4:1.5 Gb4:0.5 "
        "F4:1 Eb4:1 Db4:2")
DECK_PROG = ("Dbmaj9:2 Ab9sus4:2 Dbmaj9:2 Bbm9:2 Ebm9:2 Ab13sus4:2 Gbmaj9/Ab:2 Dbmaj9:2 "
             "Dbmaj9:2 Fm7:2 Gbmaj9:2 Bbm9:2 Ebm9:2 Ab13:2 Dbmaj9:4 "
             "Ab13sus4:4 Dbmaj9/F:2 Ab13sus4:2 Eb9:2 Ab13:2 Fm9:2 Ab13:2 "
             "Dbmaj9:2 Ab9sus4:2 Bbm9:2 Gbmaj9:2 Gbmaj9:2 Ab13sus4:2 Gbmaj9/Ab:2 Dbmaj9:2")

# Joy to the World (Handel arr. Mason, 1839), first two phrases.
JOY = "Db5:2 C5:1.5 Bb4:0.5 Ab4:3 Gb4:1 F4:2 Eb4:2 Db4:3 Ab4:1 Bb4:3 Bb4:1 C5:3 C5:1 Db5:8"
JOY_PROG = "Dbmaj9:2 Gbmaj7#11/Bb:2 Fm9:2 Ab13sus4:2 Dbmaj9/F:2 Ebm9:2 Gbmaj9:2 Ab13sus4:2 Ebm9:4 Fm9:2 Ab13:2 Dbmaj9:4 Gbmaj7#11/Db:4"

# Silent Night (Gruber, 1818) in D-flat, 3/4.
SN_MEL = ("Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 C5:3 Db5:2 Db5:1 Ab4:3 "
          "Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 "
          "Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 Gb5:1.5 Eb5:0.5 C5:1 Db5:3 F5:3 Db5:1.5 Ab4:0.5 F4:1 "
          "Ab4:1.5 Gb4:0.5 Eb4:1 Db4:3 ~:3")
SN_PROG = ("Dbmaj9:3 Bbm9:3 Gbmaj9:3 Dbmaj9/F:3 Ab9sus4:3 Ab13:3 Gbmaj7#11:3 Fm7:3 "
           "Gbmaj9:3 Ebm9:3 Dbmaj9/Ab:3 Bbm9:3 Gbmaj7#11:3 Ebm11:3 Fm7:3 Bbm9:3 "
           "Ab9sus4:3 Ab13:3 Gbmaj9:3 Dbmaj9/F:3 Ebm9:3 Ab13sus4:3 Gbmaj7#11:3 Dbmaj9:3")

INTRO_PROG = "Dbmaj9:4 Gbmaj7#11/Bb:4 Dbmaj9:4 Gbmaj9/Ab:4 Dbmaj9:4 Gbmaj7#11/Bb:4 Ebm9:4 Gbmaj9/Ab:4"
# "Jingle bells, jingle bells" and "jingle all the way" as a music box, far away.
INTRO_BELLS_L = "r:8 F6:1 F6:1 F6:2 F6:1 F6:1 F6:2 r:8 F6:1 Ab6:1 Db6:1.5 Eb6:0.5 F6:4"
INTRO_BELLS_R = "r:20 F5:1 F5:1 F5:2 r:8"
OUTRO_PROG = INTRO_PROG  # used by Region 10
# Outro (review finding: the region stopped on a full texture): the harmony settles onto a D-flat pedal and the
# last chord, G-flat maj7#11 over D-flat, lets Region 2's D-flat sub bass enter as a change of colour.
EMBERS_OUT_PROG = "Dbmaj9:4 Gbmaj7#11/Bb:4 Dbmaj9/Ab:4 Gbmaj7#11/Db:4"
# Deck the Halls' half cadence ("C5 Bb4 Ab4"): its last note, A-flat, is the tonic of Region 2.
OUTRO_VIB = "r:5 Db5:1 C5:1 Bb4:1 Ab4:4 r:4"



def build():
    global b
    b = P.block("intro", 8)
    arp_keys(b, INTRO_PROG, speeds=(3, 4))
    b.fcurve("sid1", (0, -300), (8, -100)).fcurve("sid5", (0, -250), (6, 100), (8, 0)).fcurve("sid8", (2, -300), (8, 50))
    pads(b, "r:8 " + " ".join(INTRO_PROG.split()[2:]))
    b.line("bellL", INTRO_BELLS_L, human=1)
    b.line("bellR", INTRO_BELLS_R, human=1)
    b.line("percR", "r:16 " + "z:0.5 r:0.5 " * 16, human=1)
    b.dyn(KEYS, (0, 6), (8, 8)).dyn(PADS, (2, 2), (8, 6)).dyn("percR", (4, 2), (8, 4))

    b = P.block("jingle", 16)
    arp_keys(b, JB_PROG, against=[JB])
    b.fcurve("sid1", (0, -100), (8, 150), (16, 0)).fcurve("sid5", (0, -50), (6, 200), (12, 0), (16, 100))
    b.fcurve("sid8", (0, -200), (12, 200), (16, 0))
    pads(b, JB_PROG, against=[JB])
    b.line("lead", octave(JB, -1), human=1)
    b.line("bass", two_feel(JB_PROG))
    # Shaker only in bars 9-14, one stroke per two beats (review: no sleigh-bell carpet under the whole block).
    b.line("percR", "r:32 " + "r:1 z:0.5 r:0.5 " * 12 + "r:8", human=1)
    b.line("bellR", "r:15 Ab5:0.5 Bb5:0.5 C6:16 r:32")
    b.dyn("lead", (0, 9), (4, 11), (8, 9), (12, 12), (16, 9)).dyn(KEYS, (0, 7), (12, 9), (16, 8))
    b.dyn("bass", (0, 9), (16, 10)).dyn("percR", (8, 3), (12, 4), (14, 3)).dyn(PADS, (0, 4), (12, 7), (16, 6))

    b = P.block("deck", 16)
    DECK_HI = octave(DECK, 1)
    arp_keys(b, DECK_PROG, against=[DECK_HI], speeds=(2, 2))
    sparkle(b, DECK_PROG, against=[DECK_HI])
    ostinato(b, DECK_PROG)
    b.fcurve("sid1", (0, 0), (8, 250), (16, 50)).fcurve("sid5", (0, 50), (12, 300), (16, 0)).fcurve("sid8", (0, -100), (12, 250), (16, 0))
    pads(b, DECK_PROG, against=[DECK_HI])
    b.line("wind", DECK_HI, human=1)
    b.line("lead2", guide_line(DECK_PROG, "Db4", "Bb4", against=DECK_HI), human=1)
    b.line("vib", "r:28 F5:1 F5:1 F5:2 r:28 Db6:1 C6:1 Ab5:2", human=1)  # Jingle Bells answers between phrases
    b.line("bass", two_feel(DECK_PROG))
    b.line("percL", "r:1 w:1 r:1 w:1 " * 16)
    b.dyn("wind", (0, 9), (8, 10), (12, 12), (16, 9)).dyn("lead2", (0, 5), (12, 8), (16, 6)).dyn(KEYS, (0, 7), (12, 9), (16, 7))
    b.dyn(["pluckL1", "pluckR2"], (0, 5), (12, 8), (16, 6)).dyn(["keysL3", "keysR3"], (0, 4), (12, 6), (16, 4))
    b.dyn("percL", (0, 3), (12, 5), (16, 3)).dyn(PADS, (0, 4), (12, 8), (16, 5))

    # Outro: the arpeggio thins and darkens, the pads stop, the bass sinks to D-flat 1, and a solo vibraphone
    # closes with Deck the Halls' half cadence on A-flat. Two bars of near silence lead into Region 2.
    b = P.block("embers-outro", 4)
    arp_keys(b, EMBERS_OUT_PROG, speeds=(3, 4), against=[OUTRO_VIB])
    b.line("vib", OUTRO_VIB, human=1)
    b.line("bass", "Db2:4 Bb1:4 Ab1:4 Db1:3.75 r:0.25")
    b.fcurve("sid1", (0, 0), (4, -250)).fcurve("sid5", (0, 0), (4, -250))
    b.dyn(KEYS, (0, 6), (2, 4), (4, 2)).dyn("vib", (1, 8), (3, 6)).dyn("bass", (0, 9), (4, 7))
