"""Region 5: Bells. Phasing bell minimalism, G minor to B-flat, 83.3 BPM (36 frames per beat), 3/4 against 4 and 5.

Leontovych's four-note bell cell from Shchedryk (B-flat, A, B-flat, G) is the whole first half. Three copies
of it run at once with different periods: every 3 beats (in time with the 3/4), every 4 and every 5 beats, so
they drift against each other and only meet again after 60 beats. Two of them are ring-modulated triangles
(each with an inaudible modulator a little more than an octave above, so the partials are inharmonic, like a
real bell); the 4-beat copy rings a fifth lower; the 5-beat copy is Leontovych's repeated-note bar on G. A sub
drone descends G, F, E-flat, D below them.

The moment to look up: the cell accelerates, from quarter notes to eighths to sixteenths to a two-frame and
finally a one-frame arpeggio, where rhythm becomes timbre: a single buzzing bell chord. Then Ding Dong Merrily
on High falls in cascades (its Gloria melisma in four-voice canon, each voice a bar later and a sixth or a third lower),
the Jingle Bells head rings once, the key turns to B-flat, and the arpeggio slows back down into Charles Wood's
four-part Ding Dong verse. The region ends on G7, the dominant of Region 6's C minor. See NOTES-r05.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, delayed, held_arp, arp_line  # noqa: F401
from instruments import inst, pwm, fenv, vib, ring

FPB5 = 36
M = "3/4"

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain scores, quarter note = 1 beat.

# Shchedryk (Mykola Leontovych, 1916), G minor: the soprano ostinato and its repeated-note bar.
CELL = "Bb4:1 A4:0.5 Bb4:0.5 G4:1"
UPPER = "D5:1 C5:0.5 D5:0.5 Bb4:1"
CLIMAX = ("G5:1 G5:0.5 G5:0.5 F5:0.5 Eb5:0.5 D5:1 D5:0.5 D5:0.5 C5:0.5 Bb4:0.5 "
          "C5:1 C5:0.5 C5:0.5 D5:0.5 C5:0.5 G4:1 G4:0.5 G4:0.5 G4:1")
TENOR_1 = "Eb4:3 Bb3:3 C4:3 G3:3"
TENOR_2 = "D4:3 E4:3 F4:1 Eb4:1 D4:1 G4:0.5 F4:0.5 Eb4:1 D4:1"


def pul(n):
    """Leontovych's repeated-note bar (quarter, two eighths, quarter) on one pitch."""
    return f"{n}:1 {n}:0.5 {n}:0.5 {n}:1"


# Ding Dong Merrily on High (Arbeau 1589; harmonised by Charles Wood, 1924), B-flat. Verse in four parts.
DDV = "Bb4:1 Bb4:1 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 F4:3 F4:1 G4:1 Bb4:1 Bb4:1 A4:1 Bb4:2 Bb4:2"
DDV_A = "F4:1 F4:1 G4:0.5 G4:0.5 Eb4:0.5 Eb4:0.5 C4:3 F4:1 F4:1 Eb4:1 C4:1 F4:1 F4:2 F4:2"
DDV_T = "D4:1 Bb3:1 G3:0.5 G3:0.5 C4:0.5 Bb3:0.5 A3:3 Bb3:1 Bb3:1 Bb3:1 C4:1 C4:1 D4:2 D4:2"
DDV_B = "Bb2:1 D3:1 Eb3:0.5 Eb3:0.5 C3:0.5 C3:0.5 F3:3 D3:1 Eb3:1 G3:1 F3:1 F3:1 Bb2:2 Bb2:2"
GLORIA = ("F5:1.5 Eb5:0.5 D5:0.5 Eb5:0.5 F5:0.5 D5:0.5 Eb5:1.5 D5:0.5 C5:0.5 D5:0.5 Eb5:0.5 C5:0.5 "
          "D5:1.5 C5:0.5 Bb4:0.5 C5:0.5 D5:0.5 Bb4:0.5 C5:1.5 Bb4:0.5 A4:0.5 Bb4:0.5 C5:0.5 A4:0.5 "
          "Bb4:1.5 A4:0.5 G4:0.5 A4:0.5 Bb4:0.5 G4:0.5 A4:1.5 G4:0.5 F4:1")            # 23 beats
# Jingle Bells (Pierpont, 1857), the head, in B-flat.
JB_HEAD = "D5:1 D5:1 D5:2 D5:1 D5:1 D5:2 D5:1 F5:1 Bb4:1.5 C5:0.5 D5:4"

BB_MAJOR = [58, 60, 62, 63, 65, 67, 69]


def steps(line, k, scale=BB_MAJOR):
    """Move a line by k diatonic steps of B-flat major."""
    def f(m):
        oc, pc = divmod(m - scale[0], 12)
        deg = min(range(7), key=lambda i: abs((scale[i] - scale[0]) - pc))
        o2, d2 = divmod(deg + k, 7)
        return scale[d2] + 12 * (oc + o2)
    out = []
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        out.append(tok if n == "r" else f"{name(f(midi(n)))}:{d}")
    return " ".join(out)


def phase(cell, period, total, offset=0):
    """The cell repeated every `period` beats (rests fill the gap), from beat `offset`, cut to `total` beats."""
    one = cell + (f" r:{period - beats_of(cell)}" if period > beats_of(cell) else "")
    n = int((total - offset) // period) + 1
    return cut(place(offset + n * period, (offset, " ".join([one] * n))), total)


# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Bells: ring-modulated triangles struck an octave up for two frames; each with an inaudible modulator.
    "r05_bellA": inst("triangle", [0, 10, 0, 10], table=ring("tri", up=12)),
    "r05_bellB": inst("triangle", [0, 9, 0, 11], table=ring("tri", up=19)),
    "r05_mod": inst("triangle", [0, 0, 0, 0], table=[{"wave": "none"}]),
    # The repeated-note bar: a soft triangle with a short noise strike.
    "r05_cell": inst("triangle", [1, 8, 3, 8], table=[{"wave": "noise", "note": "+36", "frames": 1}, {"wave": "tri"}]),
    # Sub drone (SID 4): a triangle through a closed low-pass, slow in and out.
    "r05_sub": inst("triangle", [11, 0, 15, 12], filt=fenv("260Hz", 3, "lowpass")),
    # Shimmer arps through band-pass filters (SIDs 1, 5 and 8): a pulse whose width keeps moving.
    "r05_shimmerL": inst("pulse", [2, 8, 9, 8], pulse=pwm(0.25, 0.5, 60, reset=False), filt=fenv("2200Hz", 8, "bandpass")),
    "r05_shimmerR": inst("pulse", [2, 8, 9, 8], pulse=pwm(0.3, 0.5, 75, reset=False), filt=fenv("2600Hz", 8, "bandpass")),
    "r05_glow": inst("pulse", [3, 8, 10, 9], pulse=pwm(0.2, 0.5, 90, reset=False), filt=fenv("1200Hz", 10, "bandpass", (3, 120), loop=1)),
    # The Jingle Bells head and the Ding Dong tune: a glockenspiel (triangle, a twelfth strike, quick decay).
    "r05_glock": inst("triangle", [0, 9, 4, 9], table=[{"wave": "tri", "note": "+19", "frames": 2}, {"wave": "tri"}]),
    # Wood's inner parts: soft pulse voices in SID 8 (band-passed) and the tenor on SID 6's channel 3.
    "r05_choir": inst("pulse", [5, 6, 11, 9], pulse=pwm(0.35, 0.5, 140, start=0.42), vibrato=vib(0.08, 4.8, 30, 30)),
    "r05_tenor": inst("sawtooth", [5, 7, 11, 9], filt=fenv("900Hz", 5, "lowpass")),
})


def bells(b, total, a_line, b_line, mods=None):
    """The two ring bells with their silent modulators (a ninth and a sharp eleventh above: inharmonic)."""
    b.line("bellL", with_inst(a_line, "r05_bellA"))
    b.line("pluckL1", with_inst(mods[0] if mods else transpose(a_line, 14), "r05_mod"))
    b.line("bellR", with_inst(b_line, "r05_bellB"))
    b.line("pluckR1", with_inst(mods[1] if mods else transpose(b_line, 18), "r05_mod"))


def build():
    # Snow, 6 bars: one bell, the cell every 3 beats, entering in the second bar; the drone under it.
    b = P.block("b-snow", 6, meter=M, seg=3, fpb=FPB5)
    bells(b, 18, phase(CELL, 3, 18, 3), "r:18")
    b.line("bass", "r:6 G1:12", inst="r05_sub")
    b.dyn("bellL", (0, 9), (6, 11)).dyn("bass", (2, 7), (6, 10))

    # Phase I, 24 bars: three copies, every 3, 4 and 5 beats; the drone moves G, F, C, G (18 beats each): the only
    # notes a semitone away from none of the bells.
    T = 72
    b = P.block("b-phase1", 24, meter=M, seg=3, fpb=FPB5)
    a_line = phase(CELL, 3, T)
    b_line = phase(transpose(CELL, -7), 4, T, 1)
    bells(b, T, a_line, b_line)
    b.line("pluckL2", phase(pul("G3"), 5, T, 2), inst="r05_cell")
    b.line("bass", "G1:18 F1:18 C2:18 G1:18", inst="r05_sub")
    b.dyn("bellL", (0, 11), (24, 11)).dyn("bellR", (0, 9), (8, 11)).dyn("pluckL2", (0, 8), (24, 10))
    b.dyn("bass", (0, 10), (24, 12))
    b.fcurve("sid4", (0, -40), (24, 60))

    # Phase II, 26 bars: the copies continue; Leontovych's upper cell and his climax join on the glockenspiel
    # (centre); his tenor lines on SID 6; shimmer arps on the drone's chords left and right.
    T = 78
    b = P.block("b-phase2", 26, meter=M, seg=3, fpb=FPB5)
    a_line = phase(CELL, 3, T)
    b_line = cut(phase(transpose(CELL, -7), 4, T, 1), 12) + " r:66"      # the low bell gives way to the tune
    bells(b, T, a_line, b_line)
    b.line("pluckL2", phase(pul("G3"), 5, T, 2), inst="r05_cell")
    b.line("pluckR2", phase(pul("C4"), 4, T, 0), inst="r05_cell")
    top = place(T, (12, " ".join([UPPER] * 4)), (36, CLIMAX), (60, " ".join([UPPER] * 2)))
    b.line("lead", with_inst(top, "r05_glock"))
    b.line("brass", with_inst(place(T, (12, TENOR_1), (36, TENOR_2), (60, TENOR_1)), "r05_tenor"))
    prog = "Gm9:12 Ebmaj7:12 Cm9:12 Gm/D:12 Ebmaj7#11:12 Cm6:9 D7sus4:9"
    b.line("bass", bass_line(prog, 26, inst="r05_sub"))
    b.line("keysL1", arp_line(prog, n=3, lo="G4", hi="G5", speed=4, inst="r05_shimmerL", key="shL"))
    b.line("keysR1", arp_line(prog, n=3, lo="D5", hi="D6", speed=3, shape="down", inst="r05_shimmerR", key="shR"))
    b.dyn(["bellL", "bellR"], (0, 11), (26, 11)).dyn(["pluckL2", "pluckR2"], (0, 9), (26, 10)).dyn("lead", (4, 11), (26, 12))
    b.dyn("brass", (4, 8), (26, 10)).dyn("bass", (0, 12), (26, 12)).dyn(["keysL1", "keysR1"], (0, 7), (26, 11))
    b.fcurve("sid1", (0, -100), (26, 150)).fcurve("sid5", (0, -100), (26, 150))

    # Acceleration, 16 bars over a D pedal: the cell in eighths, sixteenths, a two-frame, then a one-frame
    # arpeggio (one timbre). Both bells and the centre glow (SID 8) speed up together.
    T = 48
    b = P.block("b-accel", 16, meter=M, seg=2, fpb=FPB5)
    cell_n = ["Bb4", "A4", "Bb4", "G4"]
    eighth = augment(CELL, F(1, 2))
    six = "Bb4:0.25 A4:0.25 Bb4:0.25 G4:0.25"          # the cell evened out into sixteenths (1 beat)
    fast = " ".join([eighth] * 8) + " " + " ".join([six] * 12)                                 # 12 + 12 beats
    arps = " " + held_arp(cell_n, 12, speed=2) + " " + held_arp(cell_n, 12, speed=1)
    low = ["F4", "E4", "F4", "D4"]                    # a fourth below: no semitone against the upper bell or D
    arps_low = " " + held_arp(low, 12, speed=2) + " " + held_arp(low, 12, speed=1)
    bells(b, T, fast + arps, transpose(fast, -5) + arps_low,
          mods=(transpose(fast, 14) + " C6:24", transpose(transpose(fast, -5), 18) + " A5:24"))
    b.line("padL1", with_inst("r:24 " + held_arp(["G4", "Bb4", "D5", "A5"], 12, speed=2) + " "
                              + held_arp(["G4", "Bb4", "D5", "A5", "C6"], 12, speed=1), "r05_glow"))
    b.line("bass", "D1:48", inst="r05_sub")
    b.dyn(["bellL", "bellR"], (0, 10), (8, 12), (16, 13)).dyn("padL1", (8, 7), (16, 12)).dyn("bass", (0, 10), (16, 13))
    b.fcurve("sid8", (8, -100), (16, 300)).fcurve("sid4", (0, 0), (16, 150))

    # Cascades, 26 bars: the Gloria melisma falling in four-voice canon (entries 4 beats apart: a sixth below, an
    # octave and a third below, an octave and a sixth below) in B-flat; the Jingle Bells head once on the glockenspiel; the glow keeps buzzing, slower.
    T = 78
    b = P.block("b-cascade", 26, meter=M, seg=3, fpb=FPB5)
    g0 = place(T, (0, GLORIA))
    lines = [g0, steps(delayed(g0, 4, 0, T), -5), steps(delayed(g0, 8, 0, T), -9), steps(delayed(g0, 12, 0, T), -12)]
    second = place(T, (36, GLORIA))
    lines2 = [second, steps(delayed(second, 4, 0, T), -5), steps(delayed(second, 8, 0, T), -9), steps(delayed(second, 12, 0, T), -12)]
    a_line = _merge(T, lines[0], lines2[0])
    b_line = _merge(T, lines[1], lines2[1])
    bells(b, T, a_line, b_line)
    b.line("pluckL2", with_inst(_merge(T, lines[2], lines2[2]), "r05_cell"))
    b.line("pluckR2", with_inst(_merge(T, lines[3], lines2[3]), "r05_cell"))
    b.line("lead", with_inst(place(T, (60, JB_HEAD)), "r05_glock"))
    prog = "Gm9:12 Ebmaj9:12 Bb69:12 Gm9:12 Ebmaj9:12 Fsus4:6 F:6 Bb69:6"
    b.line("padL1", arp_line(prog, n=4, lo="F4", hi="F5", speed=2, inst="r05_glow", key="glow"))
    b.line("bass", bass_line(prog, 26, inst="r05_sub"))
    b.dyn(["bellL", "bellR"], (0, 12), (26, 11)).dyn(["pluckL2", "pluckR2"], (0, 10), (26, 10)).dyn("lead", (18, 12), (26, 12))
    b.dyn("padL1", (0, 10), (26, 7)).dyn("bass", (0, 12), (26, 11))
    b.fcurve("sid8", (0, 200), (26, -50))

    # Slowing, 22 bars: Wood's Ding Dong verse twice in four parts (glockenspiel, two choir pulses, tenor, sub),
    # while the shimmer slows from 2 to 4 to 9 (sixteenths) to 18 frames per step (eighths).
    T = 66
    b = P.block("b-slow", 22, meter=M, seg=2, fpb=FPB5)
    two = lambda x: x + " " + x   # noqa: E731
    b.line("lead", with_inst(place(T, (2, two(DDV)), (34, "Bb4:29 r:3")), "r05_glock"))   # echoes end before b-exit
    b.line("padL2", with_inst(place(T, (2, two(DDV_A))), "r05_choir"))
    b.line("padL3", with_inst(place(T, (2, two(DDV_T))), "r05_choir"))
    b.line("brass", with_inst(place(T, (2, two(DDV_T))), "r05_tenor"))
    b.line("bass", with_inst(place(T, (2, two(octave(DDV_B, -1))), (34, "Bb1:32")), "r05_sub"))
    prog = "Bbmaj9:16 Ebmaj9/Bb:16 Bb69:17 Ebmaj9/Bb:17"
    speeds = [2, 4, 9, 18]
    shim = " ".join(arp_line(p, n=4, lo="F4", hi="F5", speed=s, inst="r05_glow", key="glow")
                    for p, s in zip(prog.split(), speeds))
    # the shimmer is on padL1 (SID 8's band-pass); with SIDWave 0.11.0 it is on keysL1 (SID 1, which also colours
    # the glockenspiel's left echo), because on padL1 that player mistuned and dropped notes of keysL2
    sv, sf = ("padL1", "sid8") if FULL_TEXTURES else ("keysL1", "sid1")
    b.line(sv, shim)
    b.dyn("lead", (0, 11), (22, 10)).dyn(["padL2", "padL3"], (0, 8), (22, 7)).dyn("brass", (0, 8), (22, 7))
    b.dyn("bass", (0, 11), (22, 9)).dyn(sv, (0, 8), (22, 7))
    b.fcurve(sf, (0, 0), (22, -100))

    # Exit, 10 bars: B-flat to G7 through the circle; one bell keeps the cell on G and B.
    b = P.block("b-exit", 10, meter=M, seg=2, fpb=FPB5)
    prog = "Bbmaj7:3 Gm7:3 Ebmaj7:3 Cm7:3 Abmaj7:3 Fm7:3 Dm7b5:3 G7sus4:3 G7:6"
    b.line("bellL", with_inst(place(30, (0, " ".join([CELL] * 6))), "r05_bellA"))
    b.line("pluckL1", with_inst(transpose(place(30, (0, " ".join([CELL] * 6))), 14), "r05_mod"))
    b.line("keysL1", arp_line(prog, n=3, lo="F4", hi="F5", speed=9, inst="r05_shimmerL", key="shL"))
    b.line("keysR1", arp_line(prog, n=3, lo="Bb4", hi="Bb5", speed=9, shape="down", inst="r05_shimmerR", key="shR"))
    b.line("bass", bass_line(prog, 31, inst="r05_sub"))
    b.dyn("bellL", (0, 10), (6, 7)).dyn(["keysL1", "keysR1"], (0, 10), (10, 8)).dyn("bass", (0, 11), (10, 10))


def _merge(total, *lines):
    notes = []
    for ln in lines:
        notes += to_abs(parse_line(ln))[0]
    return " ".join(f"{t}:{d}" for t, d in from_abs(notes, F(total)))
