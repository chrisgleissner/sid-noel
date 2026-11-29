"""Region 10: Return. Silent Night in 3/4, Jingle Bells passed between instruments, Joy to the World, music-box
outro that leads back into Region 1 (D-flat)."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS  # noqa: F401

from r01_embers import JB, JB_A, JB_B, JB_PROG, JOY, JOY_PROG, SN_MEL, SN_PROG, INTRO_PROG, OUTRO_PROG


def build():
    global b
    b = P.block("silent-night", 24, meter="3/4", seg=4)
    arp_pair(b, SN_PROG)
    arp_keys(b, SN_PROG, lo="Db4", hi="Bb5", n=3, speeds=(4, 3), against=[SN_MEL])
    b.fcurve("sid1", (0, -200), (20, 200), (24, -100)).fcurve("sid5", (0, -150), (16, 250), (24, -50)).fcurve("sid8", (0, -100), (20, 250), (24, 0))
    pads(b, SN_PROG, lo="Ab3", hi="Ab4", against=[SN_MEL])
    b.line("lead2", SN_MEL, human=1)
    b.line("bass", two_feel(SN_PROG, meter=3))
    b.line("bellL", "r:9 Eb6:0.5 Bb5:0.5 C6:2 r:24 Eb6:0.5 Bb5:0.5 C6:2 r:33", human=1)
    b.line("vib", "r:48 Eb6:2 Eb6:1 Gb6:1.5 Eb6:0.5 C6:1 Db6:3 F6:3 r:12", human=1)
    b.dyn("lead2", (0, 8), (8, 10), (16, 9), (20, 12), (24, 7)).dyn(PADS, (0, 4), (12, 8), (20, 10), (24, 5))
    b.dyn(["pluckL2", "pluckR1"], (0, 9), (12, 8), (20, 10), (24, 6)).dyn("vib", (16, 6), (20, 9), (24, 6))
    b.dyn(["keysL1", "keysR1"], (0, 5), (20, 8), (24, 5))

    # Jingle Bells again, the melody passed between instruments: first half on the brass (right), second half on
    # the lead (centre), with a guide-tone counter-melody on the voice and the sparkle and ostinato layers.

    b = P.block("jingle2", 16)
    arp_keys(b, JB_PROG, against=[JB])
    sparkle(b, JB_PROG, against=[JB])
    ostinato(b, JB_PROG)
    b.fcurve("sid1", (0, 50), (12, 300), (16, 0)).fcurve("sid5", (0, 100), (12, 350), (16, 50)).fcurve("sid8", (0, 0), (12, 300), (16, 0))
    pads(b, JB_PROG, against=[JB])
    b.line("brass", octave(JB_A, -1) + " r:32", human=1)
    b.line("lead", "r:32 " + octave(JB_B, -1), human=1)
    b.line("lead2", guide_line(JB_PROG, "Bb3", "Gb4", against=octave(JB, -1)), human=1)
    b.line("bass", two_feel(JB_PROG))
    b.line("percR", "z:0.5 z:0.5 r:0.5 z:0.5 " * 32, human=1)
    b.line("percL", "r:1 w:1 r:1 w:1 " * 16)
    b.dyn("brass", (0, 9), (6, 11), (8, 9)).dyn("lead", (8, 10), (12, 12), (16, 9)).dyn("lead2", (0, 5), (12, 8), (16, 5))
    b.dyn(KEYS, (0, 8), (12, 10), (16, 8)).dyn(["pluckL1", "pluckR2"], (0, 5), (12, 8), (16, 6))
    b.dyn(["keysL3", "keysR3"], (0, 4), (12, 6), (16, 4)).dyn("percR", (0, 4), (12, 6), (16, 3)).dyn("percL", (0, 3), (12, 5), (16, 3))
    b.dyn(PADS, (0, 5), (12, 9), (16, 6))

    b = P.block("joy", 8)
    arp_keys(b, JOY_PROG, speeds=(2, 3), against=[JOY])
    sparkle(b, JOY_PROG, against=[JOY])
    b.fcurve("sid1", (0, 200), (8, -100)).fcurve("sid5", (0, 250), (8, -50)).fcurve("sid8", (0, 250), (8, -100))
    pads(b, JOY_PROG, against=[JOY])
    b.line("lead", JOY, human=1)
    b.line("lead2", octave(JOY, -1), human=2)
    b.line("bellL", "r:24 " + octave("Db5:0.5 C5:0.5 Bb4:0.5 Ab4:0.5 Gb4:0.5 F4:0.5 Eb4:0.5 Db4:0.5", 1) + " r:4", human=1)
    b.line("bass", two_feel(JOY_PROG, approach=0.2))
    b.dyn("lead", (0, 11), (4, 10), (6, 12), (8, 8)).dyn("lead2", (0, 7), (8, 6)).dyn(KEYS, (0, 9), (8, 7)).dyn(PADS, (0, 8), (8, 5))

    b = P.block("outro", 8)
    arp_keys(b, OUTRO_PROG, speeds=(3, 4))
    b.fcurve("sid1", (0, -100), (8, -300)).fcurve("sid5", (0, 0), (8, -250)).fcurve("sid8", (0, 0), (8, -300))
    pads(b, OUTRO_PROG)
    b.line("bellL", "r:4 F6:1 F6:1 F6:2 r:8 F6:1 Ab6:1 Db6:1.5 Eb6:0.5 F6:4 r:8", human=1)
    b.line("bellR", "r:22 Ab5:0.5 Bb5:0.5 C6:9", human=1)
    b.line("bass", [("Db2", F(4)), ("r", F(4)), ("Db2", F(4)), ("r", F(20))])
    b.dyn(KEYS, (0, 8), (8, 6)).dyn(PADS, (0, 6), (8, 2)).dyn("bass", (0, 7), (3, 5))
