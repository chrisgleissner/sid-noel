"""Region 5: Bells. Carol of the Bells in G minor, then Ding Dong Merrily on High in B-flat (release 1.0.2).

Carol of the Bells (Leontovych's Shchedryk, 1916) is the reference carol here: evolving ostinati, authentic SID
arpeggios, resonant bells. Its four-note cell never stops; what grows is how many SIDs ring it, where they stand,
and what sounds around it. Two arrangements share the material and the form (switch with BELLS):
- "A", the bell tower (chosen, reasons in docs/reviews/reference-1.0.2.md): 3/4 at 125 BPM (24 frames per beat).
  The cell is a pulse through a resonant band-pass filter that closes on every stroke (a struck bell that is pure
  SID, no ring modulation); it is rung by one SID, then thrown between left and right note by note (a hocket), then
  rung in canon by two SIDs a beat and a half apart (a hemiola against the bar); at the end it walks around four SIDs and fades.
- "B", the arpeggio machine: 3/4 at 150 BPM (20 frames per beat). The cell and its upper third are one voice, a
  one-frame two-tone arpeggio per note; a sustained one-frame chord whose filter sweeps, a running sixteenth arpeggio,
  an octave-bouncing bass and noise hi-hats drive it.

Form (60 bars, about 86 s in A): the cell alone (4) - the descending bass and the hocket (8) - the upper bell, the
tenor and the arpeggio shimmer (8) - a canon of the cell a beat and a half apart (8) - "gaily they ring" on a singing lead with a rising counter-line,
interlocking arpeggios at two speeds and a tom on every downbeat (8) - the same line low and dark under the cell an
octave up (8) - the line in canon between left and right a bar apart, reharmonised (Gm Bb/F Cm/Eb D7sus4) (8) - the
cell around four SIDs, fading and slowing (8). Then Ding Dong Merrily on High (1.0.1 arrangement, kept for phase 1).

Samples (music/digi.py): one real bell (bell_f3, retuned to G) on the first downbeat of each canon phrase in the
second climax; see SAMPLE HOOK. Everything essential stays on the SIDs.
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
    "r05_bp": inst("pulse", [0, 8, 3, 8], pw=0.5, filt=fenv("1500Hz", 12, "bandpass", (-5, 30), (-1, 60))),
    # The same bell darker and higher for the low verse (band-pass lower, less resonance).
    "r05_bp2": inst("pulse", [0, 8, 2, 8], pw=0.5, filt=fenv("1100Hz", 9, "bandpass", (-4, 30))),
    # The upper bell and the "ding dong": a triangle struck with its own octave, ringing out.
    "r05_bell": inst("triangle", [0, 10, 0, 10], table=strike("tri", 12, 1), filt=OPEN),
    # Tenor and counter-lines (SID 2 and SID 6 third channels): a sawtooth whose filter swells on every note.
    "r05_tenor": inst("sawtooth", [5, 7, 10, 8], filt=fenv("480Hz", 6, "lowpass", (12, 25), (-2, 60)),
                      vibrato=vib(0.08, 5.0, 30, 30)),
    # Arpeggio shimmer (SID 1 left, SID 5 right): a pulse chord whose width breathes; resonant low-pass opening.
    "r05_shim": inst("pulse", [3, 8, 8, 9], pulse=pwm(0.36, 0.5, 70), filt=fenv("600Hz", 9, "lowpass", (2, 150))),
    # Bass (SID 8, right): a pulse through the resonant low-pass, closing a little on every note; phase reset.
    "r05_bass": inst("pulse", [1, 9, 7, 8], pw=0.45, filt=fenv("800Hz", 10, "lowpass", (-3, 50)), hr=("test", 2)),
    # Tom on every downbeat of the climax: a noise frame, then a triangle falling an octave onto the note.
    "r05_tom": inst("triangle", [1, 9, 0, 9], table=[{"wave": "noise", "note": "+24", "frames": 1},
                                                     {"wave": "tri", "note": "+12", "slide_to": "+0", "frames": 5},
                                                     {"wave": "tri", "note": "+0"}], hr=("test", 2)),
    # The singing lead for "gaily they ring": a breathing pulse, vibrato after the note settles.
    "r05_lead": inst("pulse", [3, 6, 12, 8], pulse=pwm(0.42, 0.5, 70), table=[{"wave": "tri", "frames": 1},
                                                                              {"wave": "pulse"}],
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


def _hock(line, left="pluckL2", right="pluckR2"):
    """The cell thrown between left and right note by note."""
    a, b = hocket(line, 2)
    return {left: a, right: b}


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
    M = "3/4"
    # 1. The cell alone, 4 bars: one SID (left), the band-pass opening bar by bar.
    b = P.block("b-cell", 4, meter=M, fpb=FPB5)
    if A:
        b.line("pluckL2", cells(CELL, 4), inst="r05_bp")
        b.fcurve("sid3", (0, -200), (4, 0))
    else:
        b.line("pluckL2", with_inst(_dyads(4), "r05_dyad"))
    b.dyn("pluckL2", (0, 9), (4, 11))

    # 2. The descending bass and the hocket, 8 bars.
    b = P.block("b-bass", 8, meter=M, fpb=FPB5)
    if A:
        for role, ln in _hock(cells(CELL, 8)).items():
            b.line(role, ln, inst="r05_bp")
        b.line("padL1", bass_pattern(DESC + " " + DESC, 31, ("R", "-", "-"), 1, inst="r05_bass"))
        b.dyn("padL1", (0, 9), (8, 11))
        b.fcurve("sid3", (0, 0), (8, 80)).fcurve("sid7", (0, 0), (8, 80))
    else:
        b.line("pluckL2", with_inst(_dyads(8), "r05_dyad"))
        _drive(b, DESC + " " + DESC, 8, hats="..x..x")
    b.dyn(["pluckL2", "pluckR2"], (0, 10), (8, 11))

    # 3. The upper bell (right), the tenor (left), the arpeggio shimmer (right), 8 bars.
    b = P.block("b-upper", 8, meter=M, fpb=FPB5)
    if A:
        for role, ln in _hock(cells(CELL, 8)).items():
            b.line(role, ln, inst="r05_bp")
        b.line("padL1", bass_pattern(DESC + " " + DESC, 31, ("R", "-", "-"), 1, inst="r05_bass"))
        b.line("keysR1", chord_arp(DESC + " " + DESC, "G4", "D5", n=3, speed=2, key="shimR", inst="r05_shim"))
        b.dyn("padL1", (0, 11)).dyn("keysR1", (0, 4), (8, 6))
    else:
        b.line("pluckL2", with_inst(_dyads(8), "r05_dyad"))
        _drive(b, DESC + " " + DESC, 8)
    b.line("pluckR1", cells(UPPER, 8), inst="r05_bell")
    b.line("wind", TENOR + " " + TENOR, inst="r05_tenor")
    b.dyn(["pluckL2", "pluckR2"], (0, 11)).dyn("pluckR1", (0, 8), (8, 10)).dyn("wind", (0, 8), (8, 10))

    # 4. The canon, 8 bars: the cell on the left, the same cell on the right a beat and a half later, so the two
    # bells cross in a hemiola (at this distance they never meet a semitone apart); the "ding, dong" on the left.
    b = P.block("b-round", 8, meter=M, fpb=FPB5)
    line = cells(CELL, 8)
    if A:
        b.line("pluckL2", line, inst="r05_bp")
        b.line("pluckR2", delayed(line, F(3, 2)), inst="r05_bp")
        b.line("keysL2", place(24, (0, DING), (12, octave(DING, -1))), inst="r05_bell")
        b.line("keysL1", chord_arp(DESC + " " + DESC, "D4", "Bb4", n=3, speed=3, key="shimL", inst="r05_shim"))
        b.line("padL1", walking(DESC + " " + DESC, 31, inst="r05_bass", pattern=("R", "8", "5"), approach=False,
                                unit=1))
        b.dyn("keysL1", (0, 4), (8, 6)).dyn("padL1", (0, 11)).dyn("keysL2", (0, 9))
    else:
        b.line("pluckL2", with_inst(_dyads(8), "r05_dyad"))
        b.line("keysR1", broken(DESC + " " + DESC, [0, 1, 2, 3, 2, 1], "G4", "G5", unit=F(1, 4), n=4, key="runB",
                                inst="r05_run"))
        _drive(b, DESC + " " + DESC, 8)
        b.dyn("keysR1", (0, 6), (8, 8))
        b.line("pluckR1", cells(UPPER, 8), inst="r05_bell")
        b.dyn("pluckR1", (0, 9))
    b.dyn(["pluckL2", "pluckR2"], (0, 11))

    # 5. "Gaily they ring", 8 bars: the singing lead (left), the rising counter-line (right), interlocking arpeggios
    # (left two frames, right three), a tom on every downbeat, the articulate bass.
    _climax("b-climax", DESC_C, RISE, lead_side="lead", counter_side="brass")

    # 6. The line low and dark (left) under the cell an octave up (right), 8 bars.
    b = P.block("b-low", 8, meter=M, fpb=FPB5)
    b.line("wind", octave(CLIMAX + " " + CLIMAX, -1), inst="r05_tenor")
    if A:
        b.line("pluckR2", octave(cells(CELL, 8), 1), inst="r05_bp2")
        b.line("padL1", "G1:12 F1:12", inst="r05_bass")
        b.fcurve("sid7", (0, -100), (8, -200)).fcurve("sid2", (0, 0), (8, -60))
    else:
        b.line("pluckR2", with_inst(_dyads(8, 12), "r05_dyad"))
        _drive(b, DESC_C + " " + DESC_C, 8, hats="x.....")
    b.line("pluckR1", place(24, (6, DING), (18, DING)), inst="r05_bell")
    b.dyn("wind", (0, 11), (4, 12), (8, 10)).dyn("pluckR2", (0, 9), (8, 8)).dyn("padL1", (0, 10), (8, 8))
    b.dyn("pluckR1", (0, 8))

    # 7. The line in canon, left and right a bar apart, reharmonised, 8 bars.
    _climax("b-climax2", DESC_R, RISE_R, lead_side="lead", counter_side="brass", canon=True)

    # 8. The cell walks around four SIDs, fading; "ding, dong"; slowing into Ding Dong Merrily, 8 bars.
    b = P.block("b-fade", 8, meter=M, fpb=FPB5)
    walk = hocket(cells(CELL, 8), 4)
    for role, ln, ins in zip(("pluckL2", "pluckR2", "pluckL1", "pluckR1"), walk,
                             ("r05_bp", "r05_bp", "r05_bell", "r05_bell")):
        b.line(role, ln, inst=ins)
    b.line("lead2", place(24, (6, DING), (18, DING)), inst="r05_bell")
    b.line("padL1", "G1:24", inst="r05_bass")
    b.dyn(["pluckL2", "pluckR2", "pluckL1", "pluckR1"], (0, 10), (8, 6)).dyn("lead2", (0, 9)).dyn("padL1", (0, 9),
                                                                                                   (8, 6))
    if A:
        b.fcurve("sid3", (0, 0), (8, -250)).fcurve("sid7", (0, 0), (8, -250))
    b.tempo((6, FPB5 + 4), (7, FPB5 + 8))


def _climax(name, prog, rise, lead_side, counter_side, canon=False):
    M = "3/4"
    b = P.block(name, 8, meter=M, fpb=FPB5)
    two = CLIMAX + " " + CLIMAX
    b.line(lead_side, with_inst(two, "r05_lead"))
    if canon:
        # the same line a bar later on the right (a SID brass); the rising counter-line goes to the left tenor
        b.line(counter_side, delayed(two, 3), inst="r05_tenor")
        b.line("wind", rise + " " + rise, inst="r05_tenor")
        b.dyn(counter_side, (0, 10), (4, 12), (8, 11)).dyn("wind", (0, 8), (8, 9))
    else:
        b.line(counter_side, rise + " " + rise, inst="r05_tenor")
        b.dyn(counter_side, (0, 9), (4, 11), (8, 10))
    if A:
        b.line("pluckL2", cells(CELL, 8), inst="r05_bp")
        b.line("keysL1", chord_arp(prog + " " + prog, "D4", "Bb4", n=3, speed=2, key="shimL", inst="r05_shim"))
        b.line("keysR1", chord_arp(prog + " " + prog, "G4", "D5", n=3, speed=3, key="shimR", inst="r05_shim"))
        b.line("padL1", BASS_C + " " + BASS_C, inst="r05_bass")
        b.line("kick", " ".join(["G2:3"] * 8), inst="r05_tom")
        b.dyn(["keysL1", "keysR1"], (0, 5), (4, 7), (8, 6)).dyn("padL1", (0, 11)).dyn("kick", (0, 8))
        b.fcurve("sid3", (0, 60), (4, 150), (8, 80))
    else:
        b.line("pluckL2", with_inst(_dyads(8), "r05_dyad"))
        b.line("keysR1", broken(prog + " " + prog, [0, 1, 2, 3, 2, 1], "G4", "G5", unit=F(1, 4), n=4, key="runB",
                                inst="r05_run"))
        _drive(b, prog + " " + prog, 8, hats="x.xxx.")
        b.dyn("keysR1", (0, 7))
    b.line("pluckR1", cells(UPPER, 8), inst="r05_bell")
    b.dyn(lead_side, (0, 11), (4, 13), (8, 12)).dyn("pluckL2", (0, 10)).dyn("pluckR1", (0, 8))
    # SAMPLE HOOK: a real bell (bell_f3 retuned to G3) on the first downbeat of each phrase of the canon.
    if canon and USE_SAMPLES:
        _sample(b, 0, "bell_f3", 22, note=55)
        _sample(b, 12, "bell_f3", 18, note=55)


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
