"""Region 2: Hearth. A passacaglia, A-flat Mixolydian, 68.2 BPM (44 frames per beat): 4/4, then 3/4.

The first phrase of Good King Wenceslas, at half speed and two octaves down, is a ground bass that never stops.
It is played by one SID voice that is the instrument of the region: a bourdon (one frame of triangle, then a
square) through a resonant low-pass whose cutoff opens a little further in every variation, gliding from note
to note (portamento). Above it a reed consort (narrow, quickly breathing pulse waves, left and right) and a
filtered viol add counterpoint in variations of unequal length (8, 8, 6, 10, 8 bars), harmonised plagally and
modally: G-flat (the flat seventh), D-flat, B-flat minor, E-flat minor; no dominant seventh anywhere.

The moment to look up: in the six-bar variation the bass falls silent and the ground jumps to the top as a
glassy one-frame arpeggio, a chord heard as one timbre. Then O Tannenbaum in 3/4 (slower, 57.7 BPM) over the ground's rising
tetrachord (E-flat, F, G, A-flat), the consort's two reeds answering each other, a drone of fifths in SIDs 1
and 5; the second time the viol takes the tune an octave down and the recorder a descant above it. The
region ends on D-flat, then C7: the dominant of Region 3's F. See NOTES-r02.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, augment, octave, with_inst, counter_line, held_arp  # noqa: F401
from instruments import inst, pwm, fenv, vib, strike, breath

FPB2 = 44
FPB2_TB = 52       # the 3/4 Tannenbaum and coda at 57.7 BPM, stately (no other region pairs 3/4 with 52)

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in A-flat, quarter note = 1 beat.

# Good King Wenceslas (Piae Cantiones, 1582; words Neale, 1853).
GKW_L1 = "Ab4:1 Ab4:1 Ab4:1 Bb4:1 Ab4:1 Ab4:1 Eb4:2 F4:1 Eb4:1 F4:1 G4:1 Ab4:2 Ab4:2"
GKW_L3 = "Eb5:1 Db5:1 C5:1 Bb4:1 C5:1 Bb4:1 Ab4:2 F4:1 Eb4:1 F4:1 G4:1 Ab4:2 Ab4:2"
GKW_L4 = "Eb4:1 Eb4:1 F4:1 G4:1 Ab4:1 Ab4:1 Bb4:2 Eb5:1 Db5:1 C5:1 Bb4:1 Ab4:2 Db5:2 Ab4:4"
GROUND = augment(octave(GKW_L1, -2), 2)          # 32 beats, Ab2 ... (8 bars)
GROUND6 = augment(octave(GKW_L1, -2), F(3, 2))   # 24 beats (6 bars)

# O Tannenbaum (German traditional, Anschütz 1824), 3/4: a lead-in bar ending with the pickup, then A A B A.
TB_A = "Ab4:0.75 Ab4:0.25 Ab4:1.5 Bb4:0.5 C5:0.75 C5:0.25 C5:1.5 C5:0.5 Bb4:0.5 C5:0.5 Db5:1 G4:1 Bb4:1 Ab4:1"
TB_B = ("Eb5:0.5 C5:0.5 F5:1.5 Eb5:0.5 Eb5:0.5 Db5:0.5 Db5:1.5 Db5:0.5 Db5:0.5 Bb4:0.5 Eb5:1.5 Db5:0.5 Db5:0.5 "
        "C5:0.5 C5:1")
TB_A_END = TB_A[:-len("Ab4:1")] + "Ab4:2"
TB = "r:2.5 Eb4:0.5 " + TB_A + " r:0.5 Eb4:0.5 " + TB_A + " r:0.5 Eb5:0.5 " + TB_B + " r:0.5 Eb4:0.5 " + TB_A_END

# Harmony of the ground (8 bars; the ground note is in every chord, mostly as its bass).
H_A = ("Abadd9:2 Fm7/Ab:2 Dbmaj9/Ab:2 Bbm7:2 Ab:2 Fm9/Ab:2 Ebm7:4 Fm7:2 Ebm7:2 Dbmaj9/F:2 Eb6/G:2 "
       "Ab69:4 Gbmaj9/Ab:4")
H_B = ("Ab69:2 Db69/Ab:2 Fm9/Ab:2 Bbm9:2 Abmaj9:2 Fm9/Ab:2 Cbmaj7/Eb:4 Dbmaj9/F:2 Ebm9:2 Fm9:2 Eb6/G:2 "
       "Abmaj9:4 Db69/Ab:2 Gbmaj9/Ab:2")
H_D = ("Ab:2 Fm7/Ab:2 Gb/Ab:2 Bbm7:2 Ab:2 Dbmaj9/Ab:2 Ebm9:4 Fm7:2 Cbmaj7/Eb:2 Fm9:2 Eb6/G:2 Abmaj9:4 "
       "Gb69/Ab:4 Dbmaj9:4 Bbm9:4")                  # 10 bars: the ground and a plagal tail (Db, Bbm over Db Bb)
TETRA = "Ab/Eb:3 Fm7:3 Gm7b5:3 Abmaj7:3"             # 3/4: the tune's A phrase over E-flat, F, G, A-flat
TETRA_B = "Fm7/Eb:3 Db/F:3 Gm7b5:3 Ab:3"
TB_PROG = "Abmaj7/Eb:3 " + TETRA + " " + TETRA + " " + TETRA_B + " " + TETRA
TB_PROG2 = ("Gbmaj9/Ab:3 " + "Ab/Eb:3 Fm9:3 Gm7b5:3 Abmaj9:3 " + "Ab69/Eb:3 Dbmaj9/F:3 Gm7b5:3 Abadd9:3 "
            + "Fm9/Eb:3 Db69/F:3 Gm7b5:3 Ab:3 " + "Ab/Eb:3 Fm7:3 Gm7b5:3 Ab:3")
CODA = "Dbmaj9:3 Bbm9:3 Gbmaj9:3 Dbmaj9:3 Dbmaj7/C:3 C7sus4:3 C7:6"     # 8 bars; C7 is V of Region 3's F

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Bourdon: one frame of triangle, then a square, through a resonant low-pass (SID 4); glides between notes.
    "r02_bourdon": inst("pulse", [3, 6, 13, 9], pw=0.5, table=[{"wave": "tri", "frames": 1}, {"wave": "pulse"}],
                        filt=fenv("380Hz", 11, "lowpass"), porta=5),
    # Reeds: a narrow pulse breathing quickly (nasal), left and right with different breathing rates.
    "r02_reedL": inst("pulse", [3, 8, 10, 7], pulse=pwm(0.16, 0.3, 18, start=0.22), vibrato=vib(0.08, 5.5, 30, 20)),
    "r02_reedR": inst("pulse", [3, 8, 10, 7], pulse=pwm(0.2, 0.34, 23, start=0.26), vibrato=vib(0.08, 5.1, 35, 20)),
    # Shawm (alto, SID 2 channel 3, filtered): a sawtooth with a noise breath through a band-pass.
    "r02_shawm": inst("sawtooth", [4, 8, 10, 8], table=breath("saw"), filt=fenv("1300Hz", 7, "bandpass")),
    # Viol (tenor, SID 6 channel 3, filtered): a sawtooth through a low-pass that opens with the bow.
    "r02_viol": inst("sawtooth", [5, 8, 11, 8], filt=fenv("500Hz", 5, "lowpass", (8, 40)), vibrato=vib(0.1, 4.6, 40, 40)),
    # Glass: the ground as a one-frame chord arpeggio, a single timbre (triangle, octave strike).
    "r02_glass": inst("triangle", [2, 9, 9, 10], table=strike("tri", 12)),
    # Recorder (Tannenbaum): triangle with a noise chiff and a gentle vibrato.
    "r02_recorder": inst("triangle", [2, 7, 11, 8], table=breath("tri", "+24"), vibrato=vib(0.1, 5.2, 25, 25)),
    # Drone fifths in SIDs 1 and 5 (they also colour the recorder's echoes): a closed, square bagpipe drone.
    "r02_drone": inst("pulse", [9, 0, 15, 10], pulse=pwm(0.4, 0.5, 200, start=0.45), filt=fenv("700Hz", 3, "lowpass")),
    # Sub ground for the climax (kick voice, SID 4): plain triangle an octave under the bourdon.
    "r02_sub": inst("triangle", [4, 0, 15, 9]),
})


def _scale(prog, k):
    return " ".join(f"{s}:{F(d) * k}" for s, d in (t.rsplit(":", 1) for t in prog.split()))


def build():
    # Ground, 8 bars: the bourdon alone, the filter closed; the viol enters halfway with the tune's own phrase.
    b = P.block("h-ground", 8, seg=2, fpb=FPB2)
    b.line("bass", with_inst(GROUND, "r02_bourdon"))
    viol = counter_line(_cut_prog(H_A, 16), "Eb3", "C4", against=[_tail(GROUND, 16)], inst="r02_viol",
                        rhythm=[[2], [2], [2], [2], [2], [1, 1], [2, 2], [2]])
    b.line("brass", "r:16 " + viol)
    b.dyn("bass", (0, 9), (8, 11)).dyn("brass", (4, 8), (8, 10))
    b.fcurve("sid4", (0, -80), (8, 0)).fcurve("sid6", (4, -50), (8, 0))

    # Variation 1, 8 bars: the left reed sings the second half of the carol; the viol answers below it.
    b = P.block("h-var1", 8, seg=2, fpb=FPB2)
    b.line("bass", with_inst(GROUND, "r02_bourdon"))
    tune = GKW_L3 + " " + GKW_L4[:GKW_L4.rfind(" Ab4:4")]
    b.line("pluckL1", with_inst(tune, "r02_reedL"))
    viol = counter_line(H_A, "Ab3", "Eb4", against=[tune, GROUND], inst="r02_viol",
                        rhythm=[[1, 1], [2], [1, 1], [2], [2], [1, 1], [3, 1], [2], [1, 1], [2], [2], [3, 1], [4]])
    b.line("brass", viol)
    b.dyn("bass", (0, 11), (8, 11)).dyn("pluckL1", (0, 11), (8, 12)).dyn("brass", (0, 9), (8, 10))
    b.fcurve("sid4", (0, 0), (8, 60))

    # Variation 2, 8 bars: three parts. The right reed has the head of the tune in canon with the left reed one
    # bar later and a fifth lower; the shawm holds a slow middle line.
    b = P.block("h-var2", 8, seg=2, fpb=FPB2)
    b.line("bass", with_inst(GROUND, "r02_bourdon"))
    head = GKW_L1 + " " + "Eb5:1 Db5:1 C5:1 Bb4:1 C5:1 Bb4:1 Ab4:2 F4:1 Eb4:1 F4:1 G4:1 Ab4:4"
    right = octave(head, 0)
    left = place(32, (4, cut(transpose(head, -7), 28)))
    b.line("pluckR1", with_inst(right, "r02_reedR"))
    b.line("pluckL1", with_inst(_fit(left, 32), "r02_reedL"))
    shawm = counter_line(H_B, "C4", "Ab4", against=[right, left, GROUND], inst="r02_shawm",
                         rhythm=[[2], [2], [2], [2], [2], [2], [4], [2], [2], [2], [2], [4], [2], [2]])
    b.line("wind", shawm)
    b.dyn("bass", (0, 11), (8, 12)).dyn(["pluckL1", "pluckR1"], (0, 11), (8, 11)).dyn("wind", (0, 8), (8, 10))
    b.fcurve("sid4", (0, 60), (8, 120)).fcurve("sid2", (0, 0), (8, 100))

    # Variation 3, 6 bars: the look-up. The bass stops; the ground (in 6 bars) is on top, every note a chord of
    # its harmony played as a one-frame arpeggio, left and right; the viol alone holds the line underneath.
    b = P.block("h-var3", 6, seg=2, fpb=FPB2)
    h6 = _scale(H_A, F(3, 4))
    b.line("bellL", arp_line(h6, n=3, lo="Ab4", hi="Ab5", speed=1, inst="r02_glass", key="glL"))
    b.line("bellR", arp_line(h6, n=3, lo="Eb5", hi="Eb6", speed=1, shape="down", inst="r02_glass", key="glR"))
    b.line("pluckR2", with_inst(octave(GROUND6, 3), "r02_glass"))
    viol = counter_line(h6, "Ab3", "F4", against=[octave(GROUND6, 3)], inst="r02_viol")
    b.line("brass", viol)
    b.dyn(["bellL", "bellR"], (0, 8), (6, 10)).dyn("pluckR2", (0, 10), (6, 11)).dyn("brass", (0, 9), (6, 8))

    # Variation 4, 10 bars: the full consort and the deepest ground (sub-octave on SID 4's second channel); the
    # carol's last line in both reeds in parallel tenths, the shawm and the viol crossing in the middle.
    b = P.block("h-var4", 10, seg=2, fpb=FPB2)
    ground10 = GROUND + " Db2:4 Bb1:4"
    b.line("bass", with_inst(ground10, "r02_bourdon"))
    b.line("kick", with_inst(octave(ground10, -1), "r02_sub"))
    top = _fit(GKW_L4 + " " + GKW_L3[:GKW_L3.rfind("Ab4:2 Ab4:2")] + "Ab4:4", 40)
    b.line("pluckL1", with_inst(top, "r02_reedL"))
    under = counter_line(H_D, "Eb4", "Db5", against=[top, ground10], inst="r02_reedR",
                         rhythm=[[1, 1]] * 12 + [[2, 2]] * 4)
    b.line("pluckR1", under)
    b.line("wind", counter_line(H_D, "Ab3", "F4", against=[top, under, ground10], inst="r02_shawm"))
    b.line("brass", counter_line(H_D, "Eb3", "C4", against=[top, under, ground10], inst="r02_viol",
                                 rhythm=[[2]] * 6 + [[1, 1, 2]] + [[2]] * 8))
    b.dyn("bass", (0, 12), (6, 13), (10, 12)).dyn("kick", (0, 8), (6, 11), (10, 9))
    b.dyn(["pluckL1", "pluckR1"], (0, 11), (6, 13), (10, 11)).dyn(["wind", "brass"], (0, 9), (6, 11), (10, 9))
    b.fcurve("sid4", (0, 120), (6, 260), (10, 150)).fcurve("sid2", (0, 100), (6, 250)).fcurve("sid6", (0, 0), (6, 200))

    # Variation 5, 8 bars: the ground's notes taken in turn by the viol, the shawm and the reeds (a hocket of
    # the ground), the bourdon only on the long notes; it winds down to a sustained A-flat.
    b = P.block("h-var5", 8, seg=2, fpb=FPB2)
    b.line("bass", with_inst(place(32, (12, "Eb2:4"), (24, "Ab1:8")), "r02_bourdon"))
    g = octave(GROUND, 1)
    parts = hocket(g, 3, [0, 1, 2])
    for v, part, ins, k in (("brass", parts[0], "r02_viol", 0), ("wind", parts[1], "r02_shawm", 1),
                            ("pluckR1", parts[2], "r02_reedR", 2)):
        b.line(v, with_inst(octave(part, 1 if k else 0), ins))
    b.line("pluckL1", counter_line(H_B, "Ab4", "Eb5", against=[g, octave(parts[1], 1), octave(parts[2], 1)],
                                   inst="r02_reedL", rhythm=[[2]] * 6 + [[4]] + [[2]] * 4 + [[4]] + [[2]] * 2))
    b.dyn("bass", (0, 11), (8, 10)).dyn(["brass", "wind", "pluckR1", "pluckL1"], (0, 10), (8, 8))
    b.fcurve("sid4", (0, 150), (8, 0)).fcurve("sid2", (0, 250), (8, 0)).fcurve("sid6", (0, 200), (8, 0))

    # O Tannenbaum, 3/4, 17 bars twice: the recorder over the ground's rising tetrachord (Eb F G Ab, one per
    # bar); a drone of fifths left and right; the reeds answer each phrase's last bar.
    # The second time the tune moves down to the viol (an octave lower) and the recorder plays a descant above it.
    for k, prog in enumerate((TB_PROG, TB_PROG2)):
        b = P.block(f"h-tanne{k + 1}", 17, meter="3/4", seg=2, fpb=FPB2_TB)
        low = bass_line(prog, 34)
        b.line("bass", with_inst(low, "r02_bourdon"))
        b.line("keysL1", with_inst("Ab2:51", "r02_drone"))
        b.line("keysR1", with_inst("Eb3:51", "r02_drone"))
        if k == 0:
            b.line("lead", with_inst(TB, "r02_recorder"))
            tune = TB
        else:
            tune = octave(TB, -1)
            b.line("brass", with_inst(tune, "r02_viol"))
            desc = counter_line(prog, "Ab4", "F5", against=[tune, low], inst="r02_recorder",
                                rhythm=[[3]] + [[2, 1], [3], [1.5, 1.5], [3]] * 4)
            b.line("lead", desc)
            b.line("kick", with_inst(octave(low, -1), "r02_sub"))
        answer = counter_line(prog, "C4", "Ab4", against=[tune, low] + ([desc] if k else []),
                              inst="r02_reedL" if k == 0 else "r02_reedR", rhythm=[[3]] + [[1, 1, 1]] * 16)
        role = "pluckL1" if k == 0 else "pluckR1"
        b.line(role, answer)
        b.dyn("lead", (0, 12), (17, 12) if k == 0 else (17, 11)).dyn("bass", (0, 11), (17, 11))
        b.dyn(["keysL1", "keysR1"], (0, 6), (17, 7)).dyn(role, (0, 8), (17, 9))
        if k == 1:
            b.dyn("brass", (0, 11), (17, 12)).dyn("kick", (0, 7), (17, 9))
        b.fcurve("sid1", (0, 0), (17, 80)).fcurve("sid5", (0, 0), (17, 80))

    # Coda, 8 bars of 3/4: the plagal turn to D-flat, then C7, the dominant of F.
    b = P.block("h-coda", 8, meter="3/4", seg=2, fpb=FPB2_TB)
    b.line("lead", "Ab4:6 F4:3 Ab4:3 G4:6 E4:6", inst="r02_recorder")
    b.line("bass", bass_line(CODA, 34, inst="r02_bourdon"))
    b.line("keysL1", "Ab2:12 G2:12", inst="r02_drone")
    b.line("keysR1", "Db3:12 C3:12", inst="r02_drone")
    b.line("brass", counter_line(CODA, "F3", "C4", against=["Ab4:6 F4:3 Ab4:3 G4:6 E4:6", bass_line(CODA, 34)],
                                 inst="r02_viol"))
    b.dyn("lead", (0, 11), (8, 9)).dyn("bass", (0, 11), (8, 9)).dyn(["keysL1", "keysR1"], (0, 7), (8, 5))
    b.dyn("brass", (0, 9), (8, 7))


def _cut_prog(prog, at):
    """The progression from beat `at` on."""
    out, pos = [], F(0)
    for t in prog.split():
        s, d = t.rsplit(":", 1)
        if pos >= at:
            out.append(t)
        pos += F(d)
    return " ".join(out)


def _tail(line, at):
    out, pos = [], F(0)
    for t in line.split():
        d = F(t.rsplit(":", 1)[1])
        if pos >= at:
            out.append(t)
        pos += d
    return " ".join(out)


def _fit(line, total):
    """Pad with a rest or cut a line to `total` beats."""
    n = beats_of(line)
    if n < total:
        return line + f" r:{total - n}"
    return cut(line, total)
