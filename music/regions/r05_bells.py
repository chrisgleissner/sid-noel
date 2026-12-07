"""Region 5: Bells. Carol of the Bells in G minor, then Ding Dong Merrily on High in B-flat (release 1.0.2).

Carol of the Bells (Leontovych's Shchedryk, 1916) is the reference carol here: evolving ostinati, authentic SID
arpeggios, resonant bells. Its four-note cell never stops; what grows is how many SIDs ring it, where they stand,
and what sounds around it. Two arrangements share the material and the form (switch with BELLS):
- "A", the bell tower (chosen, reasons in docs/reviews/reference-1.0.2.md): 3/4 at 125 BPM (24 frames per beat).
  The cell is a square through a resonant band-pass that closes slowly after every stroke (a struck bell that hums,
  pure SID, no ring modulation). It is rung by one SID, then by whole bars left and right, then by pairs of bars
  against the bass loop, then in canon with a darker bell an octave up a beat and a half later; only at the end does
  it walk around four SIDs note by note and fade.
- "B", the arpeggio machine: 3/4 at 150 BPM (20 frames per beat). The cell and its upper third are one voice, a
  one-frame two-tone arpeggio per note; a sustained one-frame chord whose filter sweeps, a running sixteenth arpeggio,
  an octave-bouncing bass and noise hi-hats drive it.

Form (60 bars, about 86 s in A), sections of 4, 6, 10, 8, 8, 6, 10 and 8 bars so the edges do not fall with the
4-bar bass loop, which runs on across them; entries overlap the edges (the upper bell two bars early, the tom's roll
into the climax), and the levels rise in one crescendo to the second climax:
the cell alone - the descending bass and the cell by bars - the upper bell (struck with its twelfth), the tenor (a
sawtooth through a looping band-pass "vowel") and the glass arpeggios - the canon - "gaily they ring" on a
wave-sequenced lead (triangle, square, sawtooth in a loop) with a rising counter-line, a one-frame chord on the left
against three-frame arpeggios on the right, a tom on every downbeat - the line low and dark (the one drop) - the line
in canon between left and right a bar apart, reharmonised (Gm Bb/F Cm/Eb D7sus4), ending on a cadence - the cell
around four SIDs, fading and slowing. Then Ding Dong Merrily on High (1.0.1 arrangement, kept for phase 1).

Samples (music/digi.py): one real bell (bell_f3, retuned to G) in three exposed places: the last bar of the lone cell,
the downbeat of the low verse and the fading walk, at volume 30-36; see SAMPLE HOOK. Everything essential stays on
the SIDs.
"""
import os

from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, split_at, transpose, hocket, delayed, cut  # noqa: F401
from instruments import inst, pwm, fenv, vib, strike
from trad import bass_pattern, chorale, drums, broken
from idiom import walking, chord_arp, tag

BELLS = os.environ.get("SIDNOEL_BELLS", "A")   # "A" bell tower (chosen) or "B" arpeggio machine
USE_SAMPLES = True

FPB5 = 24 if BELLS == "A" else 20
FPB5_D = 32

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain scores, quarter note = 1 beat.

# Shchedryk (Mykola Leontovych, 1916), G minor: the ostinato, the upper bell, the climax line, the tenor.
CELL = "Bb4:1 A4:0.5 Bb4:0.5 G4:1"
UPPER = "D5:1 C5:0.5 D5:0.5 Bb4:1"
CLIMAX = ("G5:1 G5:0.5 G5:0.5 F5:0.5 Eb5:0.5 D5:1 D5:0.5 D5:0.5 C5:0.5 Bb4:0.5 "
          "C5:1 C5:0.5 C5:0.5 D5:0.5 C5:0.5 G4:1 G4:0.5 G4:0.5 G4:1")              # 4 bars
TENOR = "D4:3 D4:3 Eb4:3 D4:3"                                                     # under the descending bass
TENOR_BARS = "D4:3 D4:2 C4:1 Bb3:3 D4:2 C4:1"                                       # the tenor as 3-beat bars, moving
DESC = "Gm:3 Gm/F:3 Ebmaj7:3 D7:3"                                                 # 4 bars, the classic bass
DESC_C = "Gm:3 Gm/F:3 Cm/Eb:3 D7sus4:2 D7:1"                                       # under the climax
DESC_R = "Gm:3 Bb/F:3 Cm/Eb:3 D7sus4:2 D7:1"                                       # the canon's colour
DING = "G5:1.5 D5:1.5 G4:3"                                                        # "ding, dong" in octaves
# A counter-line that rises while the climax line falls (Bb C Eb), then turns to the dominant's seventh (C), which
# resolves to the Bb of the next bar.
RISE = "Bb3:3 C4:3 Eb4:3 D4:2 C4:1"
RISE_R = "Bb3:3 D4:3 Eb4:3 D4:2 C4:1"
# The bass, articulate: root, octave, fifth in every bar.
BASS_C = "G2:1 G3:1 Bb2:1 F2:1 F3:1 C3:1 Eb2:1 Eb3:1 Bb2:1 D2:1 D3:1 A2:1"
# Upper-third pairs of the cell for band B (one two-tone arpeggio per note).
PAIRS = [("Bb4", "D5", 1), ("A4", "C5", 0.5), ("Bb4", "D5", 0.5), ("G4", "Bb4", 1)]


def cells(cell, bars):
    return " ".join([cell] * bars)


# Ding Dong Merrily on High (Arbeau 1589; harmonised by Charles Wood, 1924), B-flat. Verse in four parts.
DDV = "Bb4:1 Bb4:1 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 F4:3 F4:1 G4:1 Bb4:1 Bb4:1 A4:1 Bb4:2 Bb4:2"
DDV_A = "F4:1 F4:1 G4:0.5 G4:0.5 Eb4:0.5 Eb4:0.5 C4:3 F4:1 F4:1 Eb4:1 C4:1 F4:1 F4:2 F4:2"
DDV_T = "D4:1 Bb3:1 G3:0.5 G3:0.5 C4:0.5 Bb3:0.5 A3:3 Bb3:1 Bb3:1 Bb3:1 C4:1 C4:1 D4:2 D4:2"
DDV_B = "Bb2:1 D3:1 Eb3:0.5 Eb3:0.5 C3:0.5 C3:0.5 F3:3 D3:1 Eb3:1 G3:1 F3:1 F3:1 Bb2:2 Bb2:2"
GLORIA = ("F5:1.5 Eb5:0.5 D5:0.5 Eb5:0.5 F5:0.5 D5:0.5 Eb5:1.5 D5:0.5 C5:0.5 D5:0.5 Eb5:0.5 C5:0.5 "
          "D5:1.5 C5:0.5 Bb4:0.5 C5:0.5 D5:0.5 Bb4:0.5 C5:1.5 Bb4:0.5 A4:0.5 Bb4:0.5 C5:0.5 A4:0.5 "
          "Bb4:1.5 A4:0.5 G4:0.5 A4:0.5 Bb4:0.5 G4:0.5 A4:1.5 G4:0.5 F4:1")            # 23 beats
HOSANNA = "Bb4:1 D5:1 C5:1 Bb4:1 A4:1 Bb4:3"                                         # 8 beats
REFRAIN = GLORIA + " Bb4:1 " + HOSANNA                                               # 32 beats
G_PROG = "Bb:4 Cm7:4 Gm:4 F:4 Gm:2 Eb:2 F:3 Bb:1 Bb:1 Gm:1 F/A:1 Gm:1 F:1 Bb:3"
STANZA = DDV + " " + DDV + " " + REFRAIN                                              # 64 beats

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

# A neutral low-pass for instruments that land on the filter owners of SIDs 3 and 7 after the band-pass bells, so the
# Ding Dong parts are not left inside a resonant band-pass.
OPEN = fenv("6000Hz", 0, "lowpass")

INSTRUMENTS.update({
    # --- Carol of the Bells ---
    # The struck bell: a square through a resonant band-pass that closes on every stroke (SIDs 3 and 7 own it).
    # It rings: sustain 6 under a long release, and the band-pass closes slowly (over about two seconds), so the
    # stroke is followed by a hum rather than a knock.
    "r05_bp": inst("pulse", [0, 9, 6, 10], pw=0.5, filt=fenv("1500Hz", 12, "bandpass", (-2, 40), (-1, 80))),
    # The answering bell of the canons, an octave up: darker (lower band-pass, less resonance), the same long ring.
    "r05_bp2": inst("pulse", [0, 9, 5, 10], pw=0.5, filt=fenv("1100Hz", 9, "bandpass", (-2, 40), (-1, 60))),
    # The upper bell and the "ding, dong": a triangle struck with its twelfth (+19, the bell's partial, not the
    # octave of the other carols), ringing out.
    "r05_bell": inst("triangle", [0, 10, 0, 10], table=strike("tri", 19, 1), filt=OPEN),
    # Tenor and counter-lines (SID 2 and SID 6 third channels): a sawtooth through a resonant band-pass that sweeps
    # up and down in a loop, a slow vowel ("ah-oh") instead of a filter swell.
    "r05_tenor": inst("sawtooth", [5, 7, 10, 8], filt=fenv("650Hz", 8, "bandpass", (5, 30), (-5, 30), loop=1),
                      vibrato=vib(0.08, 5.0, 30, 30)),
    # Glass arpeggios (SID 1 left, SID 5 right): a square chord through a fixed resonant band-pass.
    "r05_shim": inst("pulse", [3, 8, 8, 9], pw=0.5, filt=fenv("1800Hz", 10, "bandpass")),
    # Bass (SID 8, right): a sawtooth through the resonant low-pass, closing on every note; phase reset.
    "r05_bass": inst("sawtooth", [1, 9, 7, 8], filt=fenv("700Hz", 10, "lowpass", (-4, 40)), hr=("test", 2)),
    # Tom on every downbeat of the climax: a noise frame, then a triangle falling an octave onto the note.
    "r05_tom": inst("triangle", [1, 9, 0, 9], table=[{"wave": "noise", "note": "+24", "frames": 1},
                                                     {"wave": "tri", "note": "+12", "slide_to": "+0", "frames": 5},
                                                     {"wave": "tri", "note": "+0"}], hr=("test", 2)),
    # The singing lead for "gaily they ring": a breathing pulse, vibrato after the note settles.
    # The singing lead for "gaily they ring": a looping wave sequence (triangle, square, sawtooth) that gives a
    # bright, reedy vowel no single waveform has; vibrato after the note settles.
    "r05_lead": inst("pulse", [3, 6, 12, 8], pw=0.45,
                     table=([{"wave": "tri", "frames": 1}, {"wave": "pulse", "frames": 3}, {"wave": "saw", "frames": 1}],
                            0),
                     vibrato=vib(0.10, 5.2, 22, 26)),
    # --- band B ---
    "r05_dyad": inst("pulse", [0, 8, 4, 8], pw=0.5, filt=fenv("1600Hz", 10, "bandpass", (-4, 30))),
    "r05_bbass": inst("pulse", [0, 7, 5, 4], pulse=pwm(0.25, 0.45, 40),
                      filt=fenv("1400Hz", 12, "lowpass", (-25, 30)), hr=("test", 2)),
    "r05_hat": inst("noise", [1, 0, 6, 2], table=[{"wave": "noise", "note": "A7"}]),
    "r05_chord": inst("pulse", [3, 8, 10, 8], pulse=pwm(0.30, 0.5, 90),
                      filt=fenv("300Hz", 11, "lowpass", (5, 80), (-2, 80))),
    "r05_run": inst("pulse", [0, 7, 3, 7], pw=0.5, filt=fenv("1400Hz", 6, "lowpass", (-2, 60))),
    # --- Ding Dong Merrily on High (1.0.1 arrangement; OPEN filters added for SIDs 3 and 7) ---
    "r05_carillon": inst("pulse", [0, 9, 2, 9], pw=0.5, table=strike("pulse", 12, 1),
                         filt=fenv("900Hz", 5, "lowpass")),
    "r05_sub": inst("triangle", [3, 0, 15, 9], filt=fenv("500Hz", 2, "lowpass")),
    "r05_viol": inst("pulse", [5, 6, 11, 8], pulse=pwm(0.4, 0.5, 90), filt=fenv("1200Hz", 2, "lowpass")),
    "r05_recorder": inst("triangle", [2, 5, 12, 7], vibrato=vib(0.06, 5.5, 20, 20)),
    "r05_alto": inst("pulse", [2, 5, 11, 7], pw=0.5, filt=OPEN),
    "r05_bassoon": inst("pulse", [2, 6, 11, 7], pw=0.42, filt=fenv("700Hz", 3, "lowpass")),
})

A = BELLS == "A"


def _bars(prog):
    """A progression in 3/4 as a list of bars (each a list of 'Sym:beats' tokens)."""
    out, cur, acc = [], [], F(0)
    for tok in prog.split():
        cur.append(tok)
        acc += F(tok.rsplit(":", 1)[1])
        if acc >= 3:
            out.append(cur)
            cur, acc = [], F(0)
    return out


def loop(prog, start, bars):
    """`bars` bars of the repeating progression `prog`, starting at its bar `start`: a section can begin in the middle
    of the bass loop, so the harmony does not restart at every section edge."""
    pb = _bars(prog)
    return " ".join(" ".join(pb[(start + i) % len(pb)]) for i in range(bars))


def by_bar(cell, bars, sides, pattern):
    """The cell rung by whole bars in turn by the roles in `sides` (pattern: the side index for each bar)."""
    out = {r: [] for r in sides}
    for i in range(bars):
        who = sides[pattern[i % len(pattern)]]
        for r in sides:
            out[r].append(cell if r == who else "r:3")
    return {r: " ".join(v) for r, v in out.items()}


def _dyads(bars, up=0):
    """Band B: the cell and its upper third as one voice, a one-frame two-tone arpeggio on every note."""
    one = " ".join(f"{held_arp([name(midi(lo) + up), name(midi(hi) + up)], d, speed=1)}" for lo, hi, d in PAIRS)
    return " ".join([one] * bars)


def _drive(b, prog, bars, hats="x.x.x."):
    """Band B's engine for one block: octave bass, hi-hats, the sustained chord with its filter sweep."""
    b.line("padL1", walking(prog, 31, inst="r05_bbass", pattern=("R", "8"), approach=False))
    b.line("percL", drums(hats, 3 * bars, note="C3", unit=F(1, 2), inst="r05_hat"))
    b.line("keysL1", chord_arp(prog, "G3", "D5", n=3, speed=1, key="chordB", inst="r05_chord"))
    b.dyn("padL1", (0, 11)).dyn("percL", (0, 5)).dyn("keysL1", (0, 6))


def _carol():
    """Carol of the Bells, 60 bars of 3/4 in eight sections of 4, 6, 10, 8, 8, 6, 10 and 8 bars. The descending bass
    loop (4 bars) runs on across section edges, entries overlap the edges, and the levels rise in one crescendo from
    the lone bell to the canon of the second climax before the bells recede."""
    M = "3/4"
    # 1. The cell alone, 4 bars: one SID (left), the band-pass opening bar by bar; a real bell in the last bar.
    b = P.block("b-cell", 4, meter=M, fpb=FPB5)
    if A:
        b.line("pluckL2", cells(CELL, 4), inst="r05_bp")
        b.fcurve("sid3", (0, -200), (4, 0))
    else:
        b.line("pluckL2", with_inst(_dyads(4), "r05_dyad"))
    b.dyn("pluckL2", (0, 8), (4, 9))
    # SAMPLE HOOK: a real bell (bell_f3 retuned to G3) under the last bar of the lone cell, before the bass enters.
    if USE_SAMPLES:
        _sample(b, 9, "bell_f3", 36, note=55)

    # 2. The descending bass and the cell rung bar by bar, left then right, 6 bars; the upper bell (right) enters two
    # bars early, before the section changes.
    b = P.block("b-bass", 6, meter=M, fpb=FPB5)
    prog = loop(DESC, 0, 6)
    if A:
        for role, ln in by_bar(CELL, 6, ("pluckL2", "pluckR2"), (0, 1)).items():
            b.line(role, ln, inst="r05_bp")
        b.line("padL1", bass_pattern(prog, 31, ("R", "-", "-"), 1, inst="r05_bass"))
        b.dyn("padL1", (0, 9), (6, 10))
        b.fcurve("sid3", (0, 0), (6, 60)).fcurve("sid7", (0, 0), (6, 60))
    else:
        b.line("pluckL2", with_inst(_dyads(6), "r05_dyad"))
        _drive(b, prog, 6, hats="..x..x")
    b.line("pluckR1", place(18, (12, cells(UPPER, 2))), inst="r05_bell")
    b.dyn(["pluckL2", "pluckR2"], (0, 9), (6, 10)).dyn("pluckR1", (0, 8))

    # 3. The upper bell (right), the tenor (left), the arpeggio shimmer (right), 10 bars; the cell now passes by
    # pairs of bars (two left, one right), so the bell changes sides against the bass loop.
    b = P.block("b-upper", 10, meter=M, fpb=FPB5)
    prog = loop(DESC, 6, 10)
    if A:
        for role, ln in by_bar(CELL, 10, ("pluckL2", "pluckR2"), (0, 0, 1)).items():
            b.line(role, ln, inst="r05_bp")
        b.line("padL1", bass_pattern(prog, 31, ("R", "-", "-"), 1, inst="r05_bass"))
        b.line("keysR1", chord_arp(prog, "G4", "D5", n=3, speed=2, key="shimR", inst="r05_shim"))
        b.dyn("padL1", (0, 10), (10, 11)).dyn("keysR1", (0, 4), (10, 6))
    else:
        b.line("pluckL2", with_inst(_dyads(10), "r05_dyad"))
        _drive(b, prog, 10)
    b.line("pluckR1", cells(UPPER, 10), inst="r05_bell")
    b.line("wind", loop(TENOR_BARS, 2, 10), inst="r05_tenor")
    b.dyn(["pluckL2", "pluckR2"], (0, 10), (10, 11)).dyn("pluckR1", (0, 8), (10, 10)).dyn("wind", (0, 8), (10, 10))

    # 4. The canon, 8 bars: the cell on the left; the answer an octave up on the darker bell (right, quieter) a beat
    # and a half later, a hemiola against the bar; the "ding, dong" on the left; the tom rolls into the climax.
    b = P.block("b-round", 8, meter=M, fpb=FPB5)
    line = cells(CELL, 8)
    prog = loop(DESC, 0, 8)
    if A:
        b.line("pluckL2", line, inst="r05_bp")
        b.line("pluckR2", delayed(octave(line, 1), F(3, 2)), inst="r05_bp2")
        b.line("keysL2", place(24, (0, DING), (12, octave(DING, -1))), inst="r05_bell")
        b.line("keysL1", chord_arp(prog, "D4", "Bb4", n=3, speed=3, key="shimL", inst="r05_shim"))
        b.line("padL1", walking(prog, 31, inst="r05_bass", pattern=("R", "8", "5"), approach=False, unit=1))
        b.line("kick", place(24, (22, "G2:0.5 G2:0.5 G2:0.5 G2:0.5")), inst="r05_tom")
        b.dyn("keysL1", (0, 4), (8, 6)).dyn("padL1", (0, 11)).dyn("keysL2", (0, 9)).dyn("kick", (0, 7))
        b.dyn("pluckL2", (0, 11)).dyn("pluckR2", (0, 8))
    else:
        b.line("pluckL2", with_inst(_dyads(8), "r05_dyad"))
        b.line("keysR1", broken(prog, [0, 1, 2, 3, 2, 1], "G4", "G5", unit=F(1, 4), n=4, key="runB", inst="r05_run"))
        _drive(b, prog, 8)
        b.dyn("keysR1", (0, 6), (8, 8)).dyn("pluckL2", (0, 11))
        b.line("pluckR1", cells(UPPER, 8), inst="r05_bell")
        b.dyn("pluckR1", (0, 9))

    # 5. "Gaily they ring", 8 bars.
    _climax("b-climax", 8, DESC_C, RISE, levels=((0, 11), (4, 12), (8, 12)))

    # 6. The line low and dark (left) under the cell an octave up (right), 6 bars: the one drop of the crescendo.
    b = P.block("b-low", 6, meter=M, fpb=FPB5)
    low = _span(octave(CLIMAX + " " + CLIMAX, -1), 0, 18)
    b.line("wind", low, inst="r05_tenor")
    if A:
        b.line("pluckR2", octave(cells(CELL, 6), 1), inst="r05_bp2")
        b.line("padL1", "G1:9 D1:3 G1:3 F1:3", inst="r05_bass")
        b.fcurve("sid7", (0, -100), (6, -200)).fcurve("sid2", (0, 0), (6, -60))
    else:
        b.line("pluckR2", with_inst(_dyads(6, 12), "r05_dyad"))
        _drive(b, loop(DESC_C, 0, 6), 6, hats="x.....")
    b.line("pluckR1", place(18, (6, DING)), inst="r05_bell")
    b.dyn("wind", (0, 11), (4, 12), (6, 11)).dyn("pluckR2", (0, 9), (6, 8)).dyn("padL1", (0, 10), (6, 9))
    b.dyn("pluckR1", (0, 8))
    # SAMPLE HOOK: the real bell on the downbeat of the low verse, where the texture is thinnest.
    if USE_SAMPLES:
        _sample(b, 0, "bell_f3", 34, note=55)

    # 7. The line in canon, left and right a bar apart, reharmonised, 10 bars: the top of the crescendo.
    _climax("b-climax2", 10, DESC_R, RISE_R, canon=True, levels=((0, 12), (6, 13), (10, 12)))

    # 8. The cell walks around four SIDs note by note, fading; "ding, dong"; slowing into Ding Dong Merrily, 8 bars.
    b = P.block("b-fade", 8, meter=M, fpb=FPB5)
    walk = hocket(cells(CELL, 8), 4)
    for role, ln, ins in zip(("pluckL2", "pluckR2", "pluckL1", "pluckR1"), walk,
                             ("r05_bp", "r05_bp", "r05_bell", "r05_bell")):
        b.line(role, ln, inst=ins)
    b.line("lead2", place(24, (6, DING), (18, DING)), inst="r05_bell")
    b.line("padL1", "G1:24", inst="r05_bass")
    b.dyn(["pluckL2", "pluckR2", "pluckL1", "pluckR1"], (0, 10), (8, 5)).dyn("lead2", (0, 9)).dyn("padL1", (0, 9),
                                                                                                   (8, 6))
    if A:
        b.fcurve("sid3", (0, 0), (8, -250)).fcurve("sid7", (0, 0), (8, -250))
    b.tempo((6, FPB5 + 4), (7, FPB5 + 8))
    # SAMPLE HOOK: the real bell once more in the fading walk (bar 3), alone with the four bells and the pedal.
    if USE_SAMPLES:
        _sample(b, 6, "bell_f3", 30, note=55)


def _climax(name, bars, prog, rise, canon=False, levels=((0, 11), (4, 13), (8, 12))):
    """"Gaily they ring": the singing lead (left), the rising counter-line (right), interlocking arpeggios (a
    one-frame chord on the left, three frames on the right), a tom on every downbeat, the articulate bass. With
    `canon`, the line also enters a bar later on the right (the counter-line moves to the left tenor) and the phrase
    ends on a cadence."""
    M = "3/4"
    b = P.block(name, bars, meter=M, fpb=FPB5)
    n = 3 * bars
    two = CLIMAX + " " + CLIMAX
    harm = loop(prog, 0, bars)
    if bars > 8:
        harm = loop(prog, 0, bars - 2) + " D7sus4:2 D7:1 Gm:3"
    tail = " A4:2 F#4:1 G4:3" if bars > 8 else ""
    lead = with_inst(two + tail, "r05_lead")
    b.line("lead", lead)
    risen = " ".join([rise] * (bars // 4)) + (" C4:3 Bb3:3" if bars % 4 else "")
    if canon:
        b.line("brass", "r:3 " + _span(two, 0, n - 6) + " D4:3", inst="r05_tenor")
        b.line("wind", risen, inst="r05_tenor")
        b.dyn("brass", (0, 10), (4, 12), (bars, 11)).dyn("wind", (0, 8), (bars, 9))
    else:
        b.line("brass", risen, inst="r05_tenor")
        b.dyn("brass", (0, 9), (4, 11), (bars, 10))
    if A:
        # at the cadence of the canon the cell stops for the first time: two bars of silence from the bell
        b.line("pluckL2", cells(CELL, bars) if bars <= 8 else cells(CELL, bars - 2) + " r:6", inst="r05_bp")
        b.line("keysL1", chord_arp(harm, "D4", "Bb4", n=3, speed=1, key="shimL", inst="r05_shim"))
        b.line("keysR1", chord_arp(harm, "G4", "D5", n=3, speed=3, key="shimR", inst="r05_shim"))
        b.line("padL1", " ".join([BASS_C] * (bars // 4)) + (" D2:1 D3:1 A2:1 G2:3" if bars % 4 else ""),
               inst="r05_bass")
        b.line("kick", " ".join(["G2:3"] * bars), inst="r05_tom")
        b.dyn(["keysL1", "keysR1"], (0, 5), (4, 7), (bars, 6)).dyn("padL1", (0, 11)).dyn("kick", (0, 8))
        b.fcurve("sid3", (0, 60), (4, 150), (bars, 80))
    else:
        b.line("pluckL2", with_inst(_dyads(bars), "r05_dyad"))
        b.line("keysR1", broken(harm, [0, 1, 2, 3, 2, 1], "G4", "G5", unit=F(1, 4), n=4, key="runB", inst="r05_run"))
        _drive(b, harm, bars, hats="x.xxx.")
        b.dyn("keysR1", (0, 7))
    b.line("pluckR1", cells(UPPER, bars) if bars <= 8 else cells(UPPER, bars - 2) + " r:6", inst="r05_bell")
    b.dyn("lead", *levels).dyn("pluckL2", (0, 10)).dyn("pluckR1", (0, 8))


def _span(line, a, e):
    """The part of `line` between beats a and e (a note cut at a becomes a rest)."""
    out, pos = [], F(0)
    a, e = F(a), F(e)
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        s0, s1 = pos, pos + F(d)
        pos = s1
        lo, hi = max(s0, a), min(s1, e)
        if hi > lo:
            out.append(f"{'r' if s0 < a else n}:{hi - lo}")
    return " ".join(out)


def _sample(b, beat, name_, vol, note=None):
    """One sampler hit (optional enhancement; never a part)."""
    try:
        from digi import digi
    except ImportError:
        return
    digi(b, beat, name_, vol=vol, pan=8, note=note)


def build():
    _carol()
    # Ding Dong Merrily on High, four stanzas in Wood's four parts; B-flat, 4/4. After the second, the carillon
    # rings the B-flat cell alone; the third stanza is quiet (the viol has the tune, recorders below it); the
    # fourth is everything and broadens.
    for k in (1, 2, 3, 4):
        if k == 3:
            b = P.block("b-inter", 8, fpb=FPB5_D)
            b.line("wind", " ".join(["D5:1 C5:0.5 D5:0.5 Bb4:1 r:1"] * 8), inst="r05_carillon")
            b.line("pluckR2", place(32, (4, "Bb5:2 F5:2"), (12, "Bb5:2 F5:2"), (20, "Bb5:2 F5:2"), (28, "Bb5:4")),
                   inst="r05_bell")
            b.line("bass", "Bb1:16 Eb2:8 F1:8", inst="r05_sub")
            b.dyn("wind", (0, 10), (8, 8)).dyn("pluckR2", (0, 9)).dyn("bass", (0, 9))
            b.fcurve("sid2", (0, -40), (4, 80), (8, -40))
            b.tempo((7, 36))
        _ding(k)

    # Coda, 4 bars: the bells, slowing, to G7.
    b = P.block("b-coda", 4, fpb=FPB5_D)
    b.line("pluckR2", "Bb5:2 F5:2 D5:2 Bb4:2 G4:4 B4:4", inst="r05_bell")
    b.line("pluckL2", "D4:4 Eb4:4 D4:4 F4:4", inst="r05_alto")
    b.line("bass", "Bb2:4 C3:4 G2:8", inst="r05_bassoon")
    b.dyn("pluckR2", (0, 9)).dyn("pluckL2", (0, 8), (4, 6)).dyn("bass", (0, 9), (4, 8))
    b.tempo((2, 36), (3, 44))


def _ding(k):
    b = P.block(f"b-ding{k}", 16, fpb=FPB5_D)
    tune_role, tune_inst = ("brass", "r05_viol") if k == 3 else ("lead", "r05_recorder")
    b.line(tune_role, with_inst(STANZA, tune_inst))
    alto = DDV_A + " " + DDV_A + " " + chorale(G_PROG, 1, "D4", "Bb4", key=f"a{k}", avoid=[REFRAIN])[0]
    tenor = DDV_T + " " + DDV_T + " " + chorale(G_PROG, 1, "Bb3", "F4", key=f"t{k}", avoid=[REFRAIN, alto])[0]
    bass = DDV_B + " " + DDV_B + " " + bass_pattern(G_PROG, 34, ("R",), 1)
    b.line("pluckL2", with_inst(alto, "r05_alto"))
    b.line("pluckR1", with_inst(tenor, "r05_alto"))
    b.line("bass", with_inst(bass, "r05_bassoon"))
    if k in (2, 4):
        # bells mark the verse ends
        b.line("pluckR2", place(64, (12, "Bb5:2 F5:2"), (28, "Bb5:2 F5:2"), (60, "Bb5:2 Bb4:2")), inst="r05_bell")
    lv = {1: 0, 2: 0, 3: -2, 4: 1}[k]
    b.dyn(tune_role, (0, 11 + lv), (8, 12 + lv), (16, 11 + lv))
    b.dyn(["pluckL2", "pluckR1"], (0, 8 + min(lv, 0)), (8, 9 + min(lv, 0)), (16, 8 + min(lv, 0)))
    b.dyn("bass", (0, 10 + min(lv, 0))).dyn("wind", (0, 9)).dyn("pluckR2", (0, 9))
    b.fcurve("sid2", (0, 40))
    b.tempo(*(((13, 36), (14, 40), (15, 44)) if k == 4 else ((15, 36),)))
