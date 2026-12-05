"""Region 1: Embers. A nocturne on a cantus firmus, D-flat, 62.7 BPM (48 frames per beat), free 4/4.

The cycle begins (and, after Region 10, begins again) with almost nothing: two glass arpeggios, one left and one
right, each a rootless chord (third, seventh, ninth) cycling every three frames, so that a chord is one shimmer
and not a figure. Between chords only one tone of the shape moves. Then the Jingle Bells chorus enters as a
cantus firmus at four times its length, in a hollow square voice with a late vibrato: its long repeated F stays
while the chords move under it, so that the same note is the third, fifth, major seventh, ninth, thirteenth and
sharp eleventh in turn (common-tone reharmonisation). Nobody recognises the tune at that speed. The moment to
look up: a ring-modulated bell answers with the same phrase at its own speed, and a breathy inner voice replies
with the "fa la la" of Deck the Halls. The region decays instead of building, and stops on E-flat 9sus4, which
Region 2's A-flat resolves. See NOTES-r01.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, augment, octave, arp_line, with_inst, bass_line, split_at  # noqa: F401
from instruments import inst, pwm, pw_sweep, fenv, vib, breath, ring

FPB1 = 48

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in D-flat, quarter note = 1 beat.

# Jingle Bells (Pierpont, 1857), chorus.
JB = ("F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4 "
      "Gb5:1 Gb5:1 Gb5:1.5 Gb5:0.5 Gb5:1 F5:1 F5:1 F5:0.5 F5:0.5 F5:1 Eb5:1 Eb5:1 F5:1 Eb5:2 Ab5:2 "
      "F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4 "
      "Gb5:1 Gb5:1 Gb5:1 Gb5:1 Gb5:1 F5:1 F5:1 F5:0.5 F5:0.5 Ab5:1 Ab5:1 Gb5:1 Eb5:1 Db5:4")
JB_HEAD, _ = split_at(JB, 16)          # "Jingle bells, jingle bells, jingle all the way"

# Deck the Halls (Welsh traditional).
DECK = ("Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Eb4:0.5 F4:0.5 Gb4:0.5 Eb4:0.5 F4:1.5 Eb4:0.5 "
        "Db4:1 C4:1 Db4:2 "
        "Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Eb4:0.5 F4:0.5 Gb4:0.5 Eb4:0.5 F4:1.5 Eb4:0.5 "
        "Db4:1 C4:1 Db4:2 "
        "Eb4:1.5 F4:0.5 Gb4:1 Eb4:1 F4:1.5 Gb4:0.5 Ab4:1 Eb4:1 F4:0.5 G4:0.5 Ab4:1 Bb4:0.5 C5:0.5 Db5:1 "
        "C5:1 Bb4:1 Ab4:2 "
        "Ab4:1.5 Gb4:0.5 F4:1 Eb4:1 Db4:1 Eb4:1 F4:1 Db4:1 Bb4:0.5 Bb4:0.5 Bb4:0.5 Bb4:0.5 Ab4:1.5 Gb4:0.5 "
        "F4:1 Eb4:1 Db4:2")
_, DECK_TAIL = split_at(split_at(DECK, 16)[0], 8)   # "fa la la la la, la la la la" (8 beats)

CANTUS = augment(octave(JB_HEAD, -1), 4)            # 64 beats

# Harmony. A: a D-flat pedal under moving shapes. B: under the cantus, one chord per bar; the long F is the
# 3rd (Db), 5th (Bbm9), maj7 (Gbmaj7), 9th (Ebm9), 13th (Ab13sus4), #11 (Cbmaj7#11, borrowed bVII), 5th, 3rd...
A_PROG = ("Dbmaj9:4 Gbmaj7#11/Db:4 Dbmaj9:4 Bbm9/Db:4 Dbmaj9:4 Gbmaj9/Db:4 Ebm9/Db:4 Ab13sus4/Db:4")
B_PROG = ("Dbmaj9:4 Bbm9:4 Gbmaj7:4 Ebm9:4 Ab13sus4:4 Cbmaj7#11:4 Bbm7:4 Dbmaj9/F:4 "
          "Gbmaj9:4 Fm7:4 Bbm9:4 Gbmaj7:2 Ab9sus4:2 Dbmaj9:4 Bbm9:4 Gbmaj7#11:4 Ab13sus4:4")
# C: the answer at real speed; the minor-major Gbm(maj7) keeps the F; Deck's tail closes each half.
C_PROG = ("Dbmaj9:2 Bbm9:2 Gbmaj9:2 Ab13sus4:2 Dbmaj9:2 Db9:2 Gbmaj9:2 Gbmmaj7:2 Ebm9:2 Ab13:2 Dbmaj9:4 "
          "Gbmmaj7:2 Bbm9:2 Gbmaj7#11:2 Ab13sus4:2 Fm7:2 Bbm9:2 Ebm9:2 Ab13:2 Gbmaj9:2 Ab13sus4:2 Dbmaj9:4")
B_SPEEDS = [4, 4, 5, 5, 6, 6, 6, 5, 4, 4, 4, 4, 4, 4, 4, 4, 4]
D_PROG = "Dbmaj9:4 Gbmaj7#11/Bb:4 Dbmaj9/Ab:4 Gbmaj9:4 Ebm9:4 Ab13sus4:4 Gbmaj9/Ab:4 Eb9sus4:3 r:1"   # all released at the loop

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Glass: a soft triangle arpeggio voice with a slow attack, left.
    "r01_glassL": inst("triangle", [6, 8, 10, 10]),
    # Its right-hand partner: a wide square whose width drifts across chords (it never resets).
    "r01_glassR": inst("pulse", [6, 8, 9, 10], pulse=pwm(0.42, 0.5, 150, reset=False)),
    # The cantus: a hollow square that swells in, with a vibrato that waits a second and a half; each held note
    # narrows from square to a quarter width over eight seconds, so the long F changes colour while it holds.
    "r01_cantus": inst("pulse", [8, 4, 12, 11], pulse=pw_sweep(0.5, 0.25, 400), vibrato=vib(0.12, 4.2, 70, 90)),
    # The bell that answers: ring-modulated triangle, an octave strike (its modulator plays silently).
    "r01_bell": inst("triangle", [0, 11, 0, 11], table=ring("tri", up=12)),
    "r01_mod": inst("triangle", [0, 0, 0, 0], table=[{"wave": "none"}]),
    # A breathy inner voice: a noise breath into a triangle.
    "r01_air": inst("triangle", [3, 7, 10, 8], table=breath("tri"), vibrato=vib(0.10, 5.0, 20, 30)),
    # Low warm root: triangle through a closed low-pass on the bass channel.
    "r01_low": inst("triangle", [10, 0, 14, 11], filt=fenv("500Hz", 2, "lowpass")),
    # Hush: the SID 1 and SID 5 filters (which also colour the cantus's echoes) set by a low, dark pulse pedal.
    "r01_hush": inst("pulse", [12, 0, 15, 12], pw=0.5, filt=fenv("420Hz", 6, "lowpass")),
})


def build():
    # A, 8 bars: two shimmering shapes over a D-flat pedal; only the shapes move.
    b = P.block("e-shapes", 8, fpb=FPB1)
    b.line("bellL", arp_line(A_PROG, n=3, lo="F4", hi="F5", speed=3, inst="r01_glassL", key="gL"))
    b.line("bellR", place(32, (8, arp_line(A_PROG.split(" ", 2)[2], n=3, lo="Ab4", hi="Ab5", speed=4,
                                           shape="down", inst="r01_glassR", key="gR"))))
    b.line("bass", place(32, (16, "Db2:16")), inst="r01_low")
    b.dyn("bellL", (0, 5), (8, 8)).dyn("bellR", (2, 5), (8, 7)).dyn("bass", (4, 6), (8, 8))

    # B, 16 bars: the cantus (centre, with its echoes left and right) over moving chords.
    b = P.block("e-cantus", 16, fpb=FPB1)
    b.line("lead", with_inst(CANTUS, "r01_cantus"))
    av = sounding_per_chord(B_PROG, [parse_line(CANTUS)])
    b.line("bellL", arp_line(B_PROG, n=3, lo="Ab4", hi="Ab5", speed=3, inst="r01_glassL", key="gL", avoid=av))
    # the right shape slows over the long F (4, 5, 6 frames per step) and widens to four tones at Cbmaj7#11
    right = []
    for k, (tok, a) in enumerate(zip(B_PROG.split(), av)):
        right.append(arp_line(tok, n=3, lo="Bb4", hi="Bb5", speed=B_SPEEDS[k], shape="down", inst="r01_glassR",
                              key="gR", avoid=[a], extra=(12,) if tok.startswith("Cbmaj7#11") else ()))
    b.line("bellR", " ".join(right))
    b.line("bass", bass_line(B_PROG, 37), inst="r01_low")
    b.line("keysL1", "Db2:32 Gb1:4 F1:4 Bb1:8 Ab1:16", inst="r01_hush")
    b.line("keysR1", "r:4 Ab2:28 Db2:4 C2:4 Db2:24", inst="r01_hush")
    b.dyn(["keysL1", "keysR1"], (0, 6), (16, 8))
    b.dyn("lead", (0, 8), (8, 11), (12, 10), (16, 11)).dyn(["bellL", "bellR"], (0, 8), (16, 9)).dyn("bass", (0, 8), (16, 10))
    b.fcurve("sid4", (0, 0), (16, 150))

    # C, 12 bars: the bell answers with the tune at its own speed (right), Deck's tail replies (left); the cantus
    # holds the F, then the G-flat, as an inner pedal.
    b = P.block("e-answer", 12, fpb=FPB1)
    # the bell first tries two notes, then three; the whole head comes only at bar 7, answered in canon a fifth
    # below by the breathy voice two beats later
    bell = place(48, (0, "F5:1 F5:1"), (8, "F5:1 F5:1 F5:2"), (24, JB_HEAD))
    b.line("pluckR2", bell, inst="r01_bell")
    b.line("vib", octave(bell, 1), inst="r01_mod")
    air = place(48, (12, DECK_TAIL), (26, transpose(JB_HEAD, -5)))
    b.line("pluckL1", air, inst="r01_air")
    held = "F4:14 Gb4:2 F4:8 F4:16 Eb4:8"
    b.line("lead", held, inst="r01_cantus")
    av = sounding_per_chord(C_PROG, [parse_line(bell), parse_line(air), parse_line(held)])
    b.line("bellL", arp_line(C_PROG, n=3, lo="Ab4", hi="Ab5", speed=3, inst="r01_glassL", key="gL", avoid=av))
    b.line("bellR", arp_line(C_PROG, n=3, lo="Bb4", hi="Bb5", speed=4, shape="down", inst="r01_glassR", key="gR", avoid=av))
    b.line("bass", bass_line(C_PROG, 37), inst="r01_low")
    b.line("keysL1", bass_line(C_PROG, 25), inst="r01_hush")
    b.line("keysR1", "Db2:4 r:44", inst="r01_hush")
    b.dyn(["keysL1", "keysR1"], (0, 8), (12, 6))
    b.dyn("pluckR2", (0, 11), (12, 11)).dyn("pluckL1", (0, 9), (12, 10)).dyn("lead", (0, 8), (12, 7))
    b.dyn(["bellL", "bellR"], (0, 8), (12, 7)).dyn("bass", (0, 10), (12, 9))

    # D, 8 bars: everything thins; the shapes slow down (4 and 6 frames per step) and stop on E-flat 9sus4.
    b = P.block("e-embers", 8, fpb=FPB1)
    b.line("bellL", arp_line(D_PROG, n=3, lo="Ab4", hi="Ab5", speed=4, inst="r01_glassL", key="gL"))
    b.line("bellR", place(32, (0, arp_line(" ".join(D_PROG.split()[:5]), n=3, lo="Bb4", hi="Bb5", speed=6,
                                           shape="down", inst="r01_glassR", key="gR"))))
    b.line("lead", place(32, (0, "Ab4:8 F4:8"), (24, "Eb4:6")), inst="r01_cantus")
    b.line("bass", bass_line(D_PROG, 37), inst="r01_low")
    b.dyn("bellL", (0, 8), (8, 5)).dyn("bellR", (0, 7), (5, 4)).dyn("lead", (0, 8), (8, 6)).dyn("bass", (0, 9), (8, 7))
