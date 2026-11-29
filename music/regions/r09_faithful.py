"""Region 9: Faithful. O Come, All Ye Faithful (4/4) and Away in a Manger (Kirkpatrick, 3/4) in A-flat. Enters from
Region 8's Eb13, ends quietly on Ab13sus4 into Region 10's Silent Night in D-flat."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS, parse_line, octave, transpose, split_at  # noqa: F401

from r08_gloria import interlock, later, guide, pslice

# Material: public-domain carols in A-flat, quarter note = 1 beat.

# O Come, All Ye Faithful (Adeste Fideles, J. F. Wade), from G up a semitone. Bar 0 holds the pickup.
ADESTE = ("r:3 Ab4:1 "
          "Ab4:2 Eb4:1 Ab4:1 Bb4:2 Eb4:2 C5:1 Bb4:1 C5:1 Db5:1 C5:2 Bb4:1 Ab4:1 "      # O come all ye faithful
          "Ab4:2 G4:1 F4:1 G4:1 Ab4:1 Bb4:1 C5:1 G4:2 F4:1.5 Eb4:0.5 Eb4:4 "             # joyful and triumphant
          "Eb5:2 Db5:1 C5:1 Db5:2 C5:2 Bb4:1 C5:1 Ab4:1 Bb4:1 G4:2 Eb4:1 Ab4:1 "         # come and behold him
          "Ab4:1 G4:1 Ab4:1 Bb4:1 Ab4:2 Eb4:1 C5:1 C5:1 Bb4:1 C5:1 Db5:1 C5:2 Bb4:1 C5:1 "  # O come let us adore him x2
          "Db5:1 C5:1 Bb4:1 Ab4:1 G4:2 Ab4:1 Db5:1 C5:2 Bb4:1.5 Ab4:0.5 Ab4:4")         # O come let us adore him, Christ the Lord
ADESTE_PROG = ("Eb13sus4:4 "
               "Ab69:4 Bbm9:2 Eb13sus4:2 Ab69:2 Db69:2 Eb13sus4:2 Fm9:2 "
               "Fm9:2 Bb13:2 Cm7:2 Ab69:2 Cm7:2 Bb9sus4:2 Ebmaj9:2 Eb9sus4:2 "
               "Ab69/C:2 Db69:2 Bbm9:2 Ab69/C:2 Bbm9:2 Db69:2 Eb13:2 Eb9sus4:2 "
               "Ab69:4 Ab69/C:2 Fm9:2 Bbm9:2 Db69:2 Ab69/C:2 Ab69/Eb:2 "
               "Db69:2 Bbm9:2 Eb13:2 Fm9:1 Db69:1 Ab69/Eb:2 Eb13sus4:2 Ab69:4")
ADESTE_PROG2 = ("Bbm9/Eb:4 "
                "Ab69:2 Fm9:2 Db69:2 Eb13sus4:2 Fm9:2 Db69:2 Ab69/C:2 Fm9:2 "
                "Db69:2 Bb13:2 Eb6:2 Ab69:2 Cm7:2 Bb9sus4:2 Gbmaj9#11:2 Eb9sus4:2 "
                "Ab69/C:2 Gbmaj9:2 Bbm9:2 Ab69/C:2 Bbm9:2 Db69:2 Eb13:2 Eb9sus4:2 "
                "Ab69:4 Fm9:2 Db69:2 Bbm9:2 Db69:2 Ab69/C:2 Eb13sus4:2 "
                "Db69:2 Gbmaj9#11:2 Eb13:2 Fm9:1 Db69:1 Ab69/Eb:2 Eb13sus4:2 Ab69:4")

# Away in a Manger (W. J. Kirkpatrick, "Cradle Song", 1895), from F up a minor third, 3/4. Bar 0 holds the pickup;
# the last note is held for the whole final bar.
MANGER = ("r:2 Eb4:1 "
          "Ab4:1 Ab4:1 Bb4:0.5 C5:0.5 Ab4:1 Ab4:1 C5:0.5 Db5:0.5 Eb5:1 Eb5:1 F5:1 Db5:2 Bb4:0.5 C5:0.5 "
          "Db5:1 Db5:1 Eb5:1 C5:1 C5:1 Ab4:0.5 C5:0.5 Bb4:1 F4:1 Ab4:1 G4:2 Eb4:1 "
          "Ab4:1 Ab4:1 Bb4:0.5 C5:0.5 Ab4:1 Ab4:1 C5:0.5 Db5:0.5 Eb5:1 Eb5:1 F5:1 Db5:2 Bb4:0.5 C5:0.5 "
          "Db5:1 Db5:1 Eb5:1 C5:1 C5:1 Ab4:0.5 C5:0.5 Bb4:1 F4:1 G4:1 Ab4:3")
MANGER_PROG = ("Eb9sus4:3 "
               "Ab69:3 Dbmaj9/Ab:3 Dbmaj9:3 Eb13sus4:3 Bbm9:3 Fm9:3 Bbm9:1.5 Eb9sus4:1.5 Eb13:3 "
               "Ab69:3 Dbmaj9/Ab:3 Dbmaj9:3 Eb13sus4:3 Bbm9:3 Abmaj9/C:3 Bbm9:1.5 Eb13:1.5 Ab69:3")
MANGER_PROG2 = ("Bbm9/Eb:3 "
                "Fm9:3 Dbmaj9:3 Bbm9:1.5 Eb9sus4:1.5 Gbmaj9#11:3 Db69/F:3 Fm9:3 Bbm9:1.5 Eb9sus4:1.5 Eb13:3 "
                "Dbmaj9/Ab:3 Dbmaj9:3 Gbmaj9#11:3 Eb13sus4:3 Gbmaj9:3 Fm9:3 Bbm9:1.5 Eb13:1.5 Ab69:3")

INTRO_PROG = "Abmaj9:4 Dbmaj9#11/Ab:4 Fm9:4 Dbmaj9:4 Bbm9:4 Eb13sus4:4"
INTER_PROG = "Abmaj9:4 Bbm9:2 Eb13sus4:2 Dbmaj9:4 Eb13sus4:4"
OUTRO_PROG = "Abmaj9:4 Db69/Ab:4 Fm9:4 Eb13:4 Gbmaj9/Ab:4 Ab13sus4:4"  # Ab13sus4 = V of D-flat

SNOW = "Bb5:0.5 F5:0.5 G5:3"   # snow motif in A-flat
JB_HEAD = "C6:1 C6:1 C6:2"      # "jingle bells" head motif in A-flat


def build():
    global b
    # Intro: out of Region 8's Eb13 into A-flat; snow motif left and right, the Jingle Bells head on vibes.
    b = P.block("r09-intro", 6)
    arp_keys(b, INTRO_PROG, speeds=(3, 4))
    b.fcurve("sid1", (0, -200), (6, 0)).fcurve("sid5", (0, -150), (4, 150), (6, 0)).fcurve("sid8", (0, -200), (6, 0))
    pads(b, INTRO_PROG)
    b.line("bellL", "r:1 " + SNOW + " r:4 " + SNOW + " r:11", human=1)
    b.line("bellR", "r:9 " + SNOW + " r:11", human=1)
    b.line("vib", "r:12 " + JB_HEAD + " r:2 Bb5:1 Ab5:1 G5:2 r:2", human=1)
    b.line("bass", [("Ab1", F(8)), ("F1", F(4)), ("Db2", F(4)), ("Bb1", F(4)), ("Eb2", F(4))])
    b.dyn(KEYS, (0, 6), (6, 8)).dyn(PADS, (0, 3), (6, 6)).dyn(["bellL", "bellR"], (0, 8), (6, 6))
    b.dyn("vib", (3, 7), (6, 6)).dyn("bass", (0, 6), (6, 9))

    # O Come, All Ye Faithful: the verse on the voice, "come and behold him" on the flute, the refrain on the brass
    # with the lead joining an octave above for the last "O come let us adore him"; guide tones on the clarinet.
    b = P.block("r09-faithful", 21)
    a_v, rest_ = split_at(ADESTE, 36)        # bars 0-8: up to "triumphant"
    a_b, a_r = split_at(rest_, 16)           # bars 9-12: "come and behold him"
    a_r1, a_r2 = split_at(a_r, 16)           # bars 13-16, 17-20: the refrain
    arp_keys(b, ADESTE_PROG, against=[ADESTE], speeds=(2, 3))
    b.fcurve("sid1", (0, -100), (12, 150), (21, 50)).fcurve("sid5", (0, -50), (12, 200), (17, 300), (21, 50))
    b.fcurve("sid8", (0, -100), (17, 250), (21, 0))
    pads(b, ADESTE_PROG, against=[ADESTE])
    b.line("lead2", a_v + " r:48", human=1)
    b.line("wind", "r:36 " + octave(a_b, 1) + " r:32", inst="r08_flute", human=1)
    b.line("brass", "r:52 " + a_r1 + " " + a_r2, human=1)
    b.line("lead", "r:68 " + octave(a_r2, 1), human=1)
    b.line("vib", guide(pslice(ADESTE_PROG, 0, 52), "Eb4", "C5", against=a_v + " " + a_b) + [("r", F(32))], human=1)
    later(b, 52, arp_pair, pslice(ADESTE_PROG, 52))
    b.line("bass", two_feel(ADESTE_PROG))
    b.line("percL", "r:52 " + "r:1 w:1 r:1 w:1 " * 8)
    b.dyn("lead2", (0, 8), (3, 10), (6, 11), (9, 8)).dyn("wind", (9, 8), (11, 10), (13, 8))
    b.dyn("brass", (13, 9), (17, 11), (21, 9)).dyn("lead", (17, 10), (19, 12), (21, 9)).dyn("vib", (0, 5), (9, 7), (13, 5))
    b.dyn(KEYS, (0, 6), (13, 8), (19, 9), (21, 7)).dyn(PADS, (0, 4), (13, 7), (19, 9), (21, 6))
    b.dyn(["pluckL2", "pluckR1"], (13, 6), (19, 8), (21, 6)).dyn("bass", (0, 9), (13, 10), (21, 10))
    b.dyn("percL", (13, 2), (19, 4), (21, 2))

    # Away in a Manger: a lullaby on the vibraphone over nylon guitars and a slow high shimmer; the music box
    # answers each phrase end. No drums.
    b = P.block("r09-manger", 17, meter="3/4", seg=4)
    arp_pair(b, MANGER_PROG, lo="Eb3", hi="Bb4")
    arp_keys(b, MANGER_PROG, lo="Eb4", hi="C6", n=3, speeds=(4, 3), against=[MANGER])
    b.fcurve("sid1", (0, -250), (12, 0), (17, -150)).fcurve("sid5", (0, -200), (12, 100), (17, -100))
    b.fcurve("sid8", (0, -200), (12, 100), (17, -50))
    pads(b, MANGER_PROG, lo="Ab3", hi="Ab4", against=[MANGER])
    b.line("vib", MANGER, human=1)
    b.line("bellR", "r:24 Bb5:0.5 F5:0.5 G5:2 r:21 Ab5:1 Eb5:1 Ab5:1", human=1)
    b.line("bellL", "r:12 Eb6:1 Db6:1 C6:1 r:34 C6:1 r:1", human=1)
    b.line("bass", two_feel(MANGER_PROG, approach=0.2, meter=3))
    b.dyn("vib", (0, 9), (4, 11), (8, 9), (12, 11), (17, 8)).dyn(["pluckL2", "pluckR1"], (0, 7), (12, 8), (17, 5))
    b.dyn(["keysL1", "keysR1"], (0, 4), (12, 6), (17, 4)).dyn(PADS, (0, 3), (12, 6), (17, 4))
    b.dyn(["bellL", "bellR"], (0, 6), (17, 6)).dyn("bass", (0, 7), (12, 8), (17, 7))

    # Interlude: both carols at once. "O come all ye faithful" on the brass (centre-right), "Away in a manger"
    # in 4/4 on the bells, answered left and right.
    b = P.block("r09-interlude", 4)
    adeste_head = "Ab4:2 Eb4:1 Ab4:1 Bb4:2 Eb4:2 C5:1 Bb4:1 C5:1 Db5:1 C5:2 Bb4:1 Ab4:1"
    manger_44 = "Ab5:1 Ab5:1 Bb5:0.5 C6:1.5 Ab5:1 Ab5:1 C6:0.5 Db6:1.5 Eb6:1 Eb6:1 F6:2 Bb5:3 r:1"
    bl, br = interlock(manger_44)
    b.line("bellL", bl, human=1)
    b.line("bellR", br, human=1)
    b.line("brass", adeste_head, human=1)
    sparkle(b, INTER_PROG, against=[manger_44, adeste_head])
    b.fcurve("sid1", (0, 0), (4, -100)).fcurve("sid5", (0, 100), (4, -50)).fcurve("sid8", (0, 50), (4, -100))
    pads(b, INTER_PROG, against=[manger_44, adeste_head])
    b.line("bass", [("Ab1", F(4)), ("Bb1", F(2)), ("Eb2", F(2)), ("Db2", F(4)), ("Eb2", F(4))])
    b.dyn(["bellL", "bellR"], (0, 9), (4, 7)).dyn("brass", (0, 8), (2, 10), (4, 8)).dyn(["keysL3", "keysR3"], (0, 5), (4, 3))
    b.dyn(PADS, (0, 6), (4, 4)).dyn("bass", (0, 8), (4, 7))

    # Away in a Manger again, reharmonised: the voice, then the flute, with a guide-tone line on the vibes, the
    # sparkle layer and the cross-rhythm ostinato.
    b = P.block("r09-manger2", 17, meter="3/4", seg=4)
    m1, m2 = split_at(MANGER, 27)
    arp_keys(b, MANGER_PROG2, lo="Ab3", hi="Eb5", speeds=(2, 3), against=[MANGER])
    sparkle(b, MANGER_PROG2, against=[MANGER])
    ostinato(b, MANGER_PROG2)
    b.fcurve("sid1", (0, 0), (12, 200), (17, 0)).fcurve("sid5", (0, 50), (12, 250), (17, 0))
    b.fcurve("sid8", (0, 0), (12, 250), (17, -50))
    pads(b, MANGER_PROG2, against=[MANGER])
    b.line("lead2", m1 + " r:24", human=1)
    b.line("wind", "r:27 " + octave(m2, 1), inst="r08_flute", human=1)
    b.line("vib", guide(MANGER_PROG2, "Eb4", "C5", against=MANGER), human=1)
    b.line("bass", two_feel(MANGER_PROG2, meter=3))
    b.line("percR", "r:3 " + "z:0.5 r:0.5 z:0.5 z:0.5 r:1 " * 15 + "r:3", human=1)
    b.dyn("lead2", (0, 9), (4, 11), (9, 9)).dyn("wind", (9, 8), (12, 10), (17, 7)).dyn("vib", (0, 5), (12, 7), (17, 5))
    b.dyn(KEYS, (0, 6), (12, 8), (17, 6)).dyn(["pluckL1", "pluckR2"], (0, 5), (12, 7), (17, 5))
    b.dyn(["keysL3", "keysR3"], (0, 4), (12, 6), (17, 4)).dyn(PADS, (0, 5), (12, 8), (17, 6))
    b.dyn("percR", (0, 2), (12, 3), (17, 1)).dyn("bass", (0, 8), (17, 9))

    # O Come, All Ye Faithful, the full second statement: lead with ping-pong echoes, brass on "come and behold
    # him", voice and flute on the first refrain lines, then everyone on "O come let us adore him".
    b = P.block("r09-faithful2", 21)
    arp_keys(b, ADESTE_PROG2, against=[ADESTE], speeds=(2, 3))
    sparkle(b, "r:36 " + pslice(ADESTE_PROG2, 36), against=[ADESTE])
    b.fcurve("sid1", (0, 50), (13, 250), (19, 300), (21, 0))
    b.fcurve("sid5", (0, 100), (13, 300), (19, 350), (21, 0)).fcurve("sid8", (0, 0), (19, 300), (21, -50))
    pads(b, ADESTE_PROG2, against=[ADESTE])
    b.line("lead", a_v + " r:16 " + a_r1 + " " + a_r2, human=1)
    b.line("brass", "r:36 " + a_b + " r:16 " + octave(a_r2, -1), human=1)
    b.line("lead2", "r:52 " + octave(a_r1, -1) + " r:16", human=1)
    b.line("wind", "r:52 " + octave(a_r1, 1) + " " + octave(a_r2, 1), inst="r08_flute", human=1)
    b.line("vib", "r:20 " + JB_HEAD + " r:28 " + JB_HEAD + " r:28", human=1)
    bl, br = interlock(octave(a_r2, 1))
    b.line("bellL", [("r", F(68))] + bl, human=1)
    b.line("bellR", [("r", F(68))] + br, human=1)
    later(b, 36, ostinato, pslice(ADESTE_PROG2, 36))
    arp_pair(b, ADESTE_PROG2)
    b.line("bass", two_feel(ADESTE_PROG2))
    b.line("percL", "r:36 " + "r:1 w:1 r:1 w:1 " * 12)
    b.line("percR", "r:52 " + "z:0.5 z:0.5 r:0.5 z:0.5 " * 14 + "r:4", human=1)
    b.dyn("lead", (0, 10), (6, 12), (9, 10), (13, 11), (19, 13), (21, 10)).dyn("brass", (9, 9), (11, 11), (13, 8), (17, 9), (21, 8))
    b.dyn("lead2", (13, 7), (17, 8)).dyn("wind", (13, 6), (17, 8), (21, 6)).dyn("vib", (5, 7), (6, 6), (12, 7), (13, 6))
    b.dyn(["bellL", "bellR"], (17, 7), (19, 9), (21, 6)).dyn(["pluckL2", "pluckR1"], (0, 6), (13, 8), (21, 6))
    b.dyn(["pluckL1", "pluckR2"], (9, 5), (17, 8), (21, 5)).dyn(KEYS, (0, 7), (13, 9), (19, 10), (21, 7))
    b.dyn(["keysL3", "keysR3"], (9, 4), (19, 6), (21, 4)).dyn(PADS, (0, 5), (13, 8), (19, 10), (21, 6))
    b.dyn("bass", (0, 9), (13, 10), (21, 9)).dyn("percL", (9, 2), (19, 4), (21, 2)).dyn("percR", (13, 2), (19, 4), (21, 1))

    # Outro: quiet. The snow motif, the last line of Away in a Manger ("asleep on the hay") on the music box, then
    # Gbmaj9/Ab and Ab13sus4, the dominant of D-flat, so Silent Night follows.
    b = P.block("r09-outro", 6)
    arp_keys(b, OUTRO_PROG, speeds=(3, 4))
    b.fcurve("sid1", (0, -100), (6, -300)).fcurve("sid5", (0, -50), (6, -250)).fcurve("sid8", (0, -50), (6, -300))
    pads(b, OUTRO_PROG)
    b.line("bellR", "r:1 " + SNOW + " r:19", human=1)
    b.line("bellL", "r:4 Db6:1 Db6:1 Eb6:2 C6:1 C6:1 Ab5:0.5 C6:1.5 Bb5:1 F5:1 G5:2 Ab5:4 r:4", human=1)
    b.line("bass", [("Ab1", F(8)), ("F1", F(4)), ("Eb2", F(4)), ("Ab1", F(8))])
    b.dyn(KEYS, (0, 7), (6, 4)).dyn(PADS, (0, 5), (6, 2)).dyn("bass", (0, 7), (6, 4)).dyn(["bellL", "bellR"], (0, 7), (6, 5))
