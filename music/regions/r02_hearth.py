"""Region 2: Hearth. Good King Wenceslas (4/4) and O Tannenbaum (3/4) in A-flat major.

Character: comforting, with a very deep bass line. The floor is a sustained octave-1 sub bass under low strings;
the middle register is kept clear for written counterpoint. Both carols open with the same four notes
(A-flat three times, then B-flat): the region is built on that shared head.

Enters from Region 1's D-flat (IV of A-flat) and ends on D-flat maj7#11 -> C9, the dominant of Region 3's F,
with C held as the common tone. Form, voice plan and decisions: NOTES-r02.md.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, PADS, INSTRUMENTS, beats_of, octave, transpose, arp_keys, st  # noqa: F401
from kit import progression, parse_line, sounding_per_chord, rolled_keys

# ---------------------------------------------------------------------------------------------------------------
# Region-local instruments.

# Sub bass on SID 4 (the only filtered voice there): a square wave through a low, slightly resonant low-pass,
# so octave 1 has a fundamental at 35-60 Hz and enough third and fifth harmonic to be heard on small speakers.
# b.fcurve("sid4", ...) opens the filter: the bass "speaks" at climaxes.
INSTRUMENTS["r02_sub"] = {
    "waveform": "pulse", "pulse_width": 0.5, "adsr": [5, 0, 15, 9], "hard_restart": {"frames": 0},
    "pulsetable": {"loop": 1, "steps": [{"set": 0.5}, {"add": -2, "frames": 100}, {"add": 2, "frames": 100}]},
    "filtertable": [{"cutoff": "280Hz", "resonance": 7, "type": "lowpass"}],
}
# The same bass with a quicker attack and shorter release, for the passage where the bass sings a carol.
INSTRUMENTS["r02_subm"] = {
    "waveform": "pulse", "pulse_width": 0.5, "adsr": [3, 0, 15, 6], "hard_restart": {"frames": 0},
    "pulsetable": {"loop": 1, "steps": [{"set": 0.5}, {"add": -2, "frames": 100}, {"add": 2, "frames": 100}]},
    "filtertable": [{"cutoff": "420Hz", "resonance": 7, "type": "lowpass"}],
}
# Low strings on SID 8 (detuned second desk on socket SID 9): sawtooth through a dark low-pass.
INSTRUMENTS["r02_warm"] = {
    "waveform": "sawtooth", "adsr": [9, 8, 11, 10], "hard_restart": {"frames": 0},
    "vibrato": {"depth": 0.06, "rate": 4.5, "delay": 40, "fade": 60},
    "filtertable": [{"cutoff": "900Hz", "resonance": 3, "type": "lowpass"}],
}
# A string voice that re-articulates repeated notes (a cantus firmus needs its rhythm).
INSTRUMENTS["r02_viola"] = {
    "waveform": "sawtooth", "adsr": [6, 8, 11, 8], "hard_restart": {"frames": 0},
    "vibrato": {"depth": 0.08, "rate": 4.8, "delay": 30, "fade": 50},
    "filtertable": [{"cutoff": "900Hz", "resonance": 3, "type": "lowpass"}],
}
# Cello on the unfiltered SIDs 3 and 7: triangle body with a one-frame pulse bow noise, delayed vibrato.
INSTRUMENTS["r02_cello"] = {
    "waveform": "triangle", "pulse_width": 0.45, "adsr": [3, 7, 12, 7],
    "wavetable": [{"wave": "pulse", "frames": 1}, {"wave": "tri"}],
    "vibrato": {"depth": 0.1, "rate": 4.8, "delay": 24, "fade": 40},
}

# Sustained drone for socket SID 10. That SID has no filter owner, so its instruments must not carry a
# filter table (kit's pwmpad does, which sets filter mode bits the configuration does not expect).
INSTRUMENTS["r02_air"] = {
    "waveform": "pulse", "pulse_width": 0.5, "adsr": [9, 8, 12, 11], "hard_restart": {"frames": 0},
    "pulsetable": {"loop": 1, "steps": [{"set": 0.12}, {"add": 4, "frames": 120}, {"add": -4, "frames": 120}]},
    "vibrato": {"depth": 0.05, "rate": 4, "delay": 40, "fade": 60},
}

# Flute for octaves 5-6: kit's flute puts its breath chiff two octaves above the note, which leaves the SID
# frequency range above B5. Here the chiff is a fixed noise pitch.
INSTRUMENTS["r02_flute"] = {
    "waveform": "triangle", "adsr": [3, 6, 13, 7],
    "wavetable": [{"wave": "noise", "note": "C7", "frames": 1}, {"wave": "tri", "note": "+0"}],
    "vibrato": {"depth": 0.14, "rate": 5.2, "delay": 18, "fade": 30},
    "filtertable": [{"cutoff": "6000Hz", "resonance": 0, "type": "lowpass"}],
}

# ---------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in A-flat, quarter note = 1 beat.

# Good King Wenceslas (Piae Cantiones 1582, words Neale 1853). Standard hymn version, 17 bars of 4/4; the last
# line has three bars ("fu-" two halves, "-el" a whole note).
GKW_L1 = "Ab4:1 Ab4:1 Ab4:1 Bb4:1 Ab4:1 Ab4:1 Eb4:2 F4:1 Eb4:1 F4:1 G4:1 Ab4:2 Ab4:2"
GKW_L3 = "Eb5:1 Db5:1 C5:1 Bb4:1 C5:1 Bb4:1 Ab4:2 F4:1 Eb4:1 F4:1 G4:1 Ab4:2 Ab4:2"
GKW_L4 = "Eb4:1 Eb4:1 F4:1 G4:1 Ab4:1 Ab4:1 Bb4:2 Eb5:1 Db5:1 C5:1 Bb4:1 Ab4:2 Db5:2 Ab4:4"
GKW = " ".join([GKW_L1, GKW_L1, GKW_L3, GKW_L4])  # 68 beats

# The same lines as a lilting 3/4 (second dress): four bars per line, pitches unchanged.
GKW_W1 = "Ab4:0.75 Ab4:0.25 Ab4:1.5 Bb4:0.5 Ab4:1 Ab4:1 Eb4:1 F4:1 Eb4:0.5 F4:0.5 G4:2 Ab4:2"            # 12
GKW_W3 = "Eb5:1 Db5:0.5 C5:0.5 Bb4:1 C5:0.5 Bb4:0.5 Ab4:2 F4:1 Eb4:0.5 F4:0.5 G4:1 Ab4:3"                  # 12
GKW_W4 = "Eb4:1 Eb4:1 F4:0.5 G4:0.5 Ab4:0.5 Ab4:0.5 Bb4:2 Eb5:1 Db5:1 C5:0.5 Bb4:0.5 Ab4:3 Db5:3 Ab4:3"    # 18

# O Tannenbaum (German folk tune, words Anschuetz 1824), 3/4 with eighth-note pickups. Form A A B A, 16 bars.
# "O Tan-nen-baum, o" is dotted eighth, sixteenth, dotted quarter, eighth (the second "o" is a pickup).
TB_A = "Ab4:0.75 Ab4:0.25 Ab4:1.5 Bb4:0.5 C5:0.75 C5:0.25 C5:1.5 C5:0.5 Bb4:0.5 C5:0.5 Db5:1 G4:1 Bb4:1 Ab4:1"  # 11
TB_B = "Eb5:0.5 C5:0.5 F5:1.5 Eb5:0.5 Eb5:0.5 Db5:0.5 Db5:1.5 Db5:0.5 Db5:0.5 Bb4:0.5 Eb5:1.5 Db5:0.5 Db5:0.5 C5:0.5 C5:1"  # 11
TB_A_END = TB_A[:-len("Ab4:1")] + "Ab4:2"
# Block of 17 bars: one lead-in bar ending with the pickup, then A A B A; the last note is held.
TB = "r:2.5 Eb4:0.5 " + TB_A + " r:0.5 Eb4:0.5 " + TB_A + " r:0.5 Eb5:0.5 " + TB_B + " r:0.5 Eb4:0.5 " + TB_A_END
# The A phrase in augmentation (every value doubled) with its pickup: the cantus firmus of the chorale prelude.
TB_CF = "Eb4:1 Ab4:1.5 Ab4:0.5 Ab4:3 Bb4:1 C5:1.5 C5:0.5 C5:3 C5:1 Bb4:1 C5:1 Db5:2 G4:2 Bb4:2 Ab4:4"        # 25

# Jingle Bells head on C, the third of A-flat and the common tone of the pivot into F.
JB_HEAD = "C5:1 C5:1 C5:2"


def place(total, *items):
    """Note string of total beats with each (start, text) fragment at its start beat and rests between."""
    out, pos = [], F(0)
    for start, txt in items:
        start = F(start)
        assert start >= pos, (start, pos)
        if start > pos:
            out.append(f"r:{float(start - pos):g}")
        out.append(txt)
        pos = start + beats_of(txt)
    assert total >= pos, (total, pos)
    if total > pos:
        out.append(f"r:{float(total - pos):g}")
    return " ".join(out)


def ev_str(ev):
    return " ".join(f"{t}:{float(d):g}" for t, d in ev)


class _Capture:
    def __init__(self):
        self.lines = {}

    def line(self, role, ev, **kw):
        self.lines[role] = list(ev)


def strings(b, prog, lo="Ab2", hi="C4", inst="r02_warm", against=(), key="strings", roles=PADS):
    """Sustained three-part strings on SID 8 (socket SID 9 doubles them detuned), voiced clear of `against`."""
    items = progression(prog)
    avoid = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else None
    lines, st[key] = rolled_keys(P, prog, [f"x:{d}" for s, d in items if s != "r"], len(roles), lo, hi,
                                 start=st.get(key), roll=0, spread=0, unit=F(1), avoid=avoid)
    for k, ln in enumerate(lines):
        b.line(roles[k], ln, inst=inst)


def harp(b, prog, roles, lo, hi, speeds, n=3, against=(), key="harp", min_beats=0):
    """Chord arpeggio on one or two voices of one side. kit.arp_keys always writes a mirrored left/right pair;
    here each side gets its own voicing, register and speed (review: SIDs 1 and 5 must not mirror)."""
    cap = _Capture()
    arp_keys(cap, prog, n=n, lo=lo, hi=hi, speeds=speeds, roles=("a", "b"), against=against, key=key,
             min_beats=min_beats)
    for role, src in zip(roles, ("a", "b")):
        b.line(role, cap.lines[src])


SUB = "r02_sub"
CELLO = "r02_cello"


def build():
    # -----------------------------------------------------------------------------------------------------------
    # Ground: the sub bass alone on Region 1's D-flat, then low strings. The voice asks the question both carols
    # share (A-flat three times, B-flat) and goes up to C like O Tannenbaum; a low cello answers with the same
    # head and falls to E-flat like Wenceslas. No arpeggio, nothing above middle C.
    b = P.block("r02-ground", 4)
    b.line("bass", "Db1:12 Eb1:4", inst=SUB)
    vox = "r:4 Ab3:1 Ab3:1 Ab3:1 Bb3:1 C4:4 r:4"
    cel = "r:8 Ab2:1 Ab2:1 Ab2:1 Bb2:1 Ab2:1 Ab2:1 Eb2:2"
    strings(b, "r:4 Dbmaj9:8 Eb9sus4:4", against=[vox, cel])
    b.line("lead2", vox)
    b.line("pluckR2", cel, inst=CELLO)
    b.fcurve("sid8", (0, -80), (4, 0)).fcurve("sid4", (0, -10), (4, 0))
    b.dyn("bass", (0, 7), (4, 8)).dyn(PADS, (1, 3), (4, 5)).dyn("lead2", (1, 7), (3, 8)).dyn("pluckR2", (2, 9), (4, 8))

    # -----------------------------------------------------------------------------------------------------------
    # Good King Wenceslas, first statement.
    # Line 1: clarinet alone over the sub bass and low strings. Line 2: canon at the octave, one bar apart
    # (clarinet left, vibraphone right). Lines 3-4: the flugelhorn takes the tune on the right, the clarinet
    # moves to a written counter-line that runs in eighths where the tune holds; one slow harp arpeggio on the
    # left only. The cadence is plagal with the minor subdominant (D-flat minor 6), not a 6/9.
    b = P.block("wenceslas", 17)
    p1 = "Abadd9:8 Dbmaj7#11:4 Eb9sus4:2 Abadd9:2"
    p2 = "Fm7:4 Dbmaj7:2 Ab/C:2 Bbm7:2 Eb9:2 Ab/C:2 Eb9sus4:1 Eb9:1"
    p3 = "Db69:2 Fm7:2 Bbm9:2 Ab/C:2 Gbmaj9:2 Eb9:2 Fm9:2 Db69:2"
    p4 = "Ab/Eb:2 Eb9:2 Fm9:2 Eb9sus4:2 Db69:2 Fm7:2 Bbm7:2 Dbm6:2 Abadd9:4"
    prog = " ".join([p1, p2, p3, p4])
    clar = " ".join([
        GKW_L1,
        "Ab4:1 Ab4:1 Ab4:1 Bb4:1 Ab4:1 Ab4:1 Eb4:2 F4:1 Eb4:1 F4:1 G4:1 Ab4:2 Ab4:1 r:1",
        "F4:2 Eb4:2 F4:2 C4:0.5 Eb4:0.5 F4:0.5 Eb4:0.5 Bb4:2 Bb4:1 Db5:1 C5:0.5 Bb4:0.5 C5:0.5 Eb5:0.5 F5:1 Eb5:1",
        "C5:1 Bb4:0.5 Ab4:0.5 Bb4:1 Db5:1 C5:2 Ab4:0.5 G4:0.5 F4:0.5 Eb4:0.5 F4:2 Eb4:2 F4:1 Db4:1 E4:2 Eb4:4"])
    horn = place(68, (32, GKW_L3 + " " + GKW_L4))
    canon = place(68, (20, "Ab5:1 Ab5:1 Ab5:1 Bb5:1 Ab5:1 Ab5:1 Eb5:2 F5:1 Eb5:1 F5:1 G5:1 Ab5:2"))
    b.line("wind", clar)
    b.line("brass", horn)
    b.line("vib", canon)
    b.line("bass", "Ab1:8 Db1:4 Eb1:2 Ab1:2 F1:4 Db1:2 C1:2 Bb1:2 Eb1:2 C1:2 Eb1:2 "
                   "Db1:2 F1:2 Bb1:2 C2:2 Gb1:2 Eb1:2 F1:2 Db1:2 Eb1:4 F1:2 Eb1:2 Db1:2 F1:2 Bb1:2 Db1:2 Ab1:4", inst=SUB)
    strings(b, prog, against=[clar, horn, canon])
    harp(b, "r:32 " + p3 + " " + p4, ("keysL1", "keysL3"), "Ab4", "Eb6", (4, 6), against=[clar, horn], min_beats=2)
    b.fcurve("sid8", (0, -60), (8, 0), (13, 90), (17, -20)).fcurve("sid1", (8, -100), (13, 50), (17, -100))
    b.fcurve("sid2", (0, -40), (4, 40), (8, 0)).fcurve("sid6", (8, -40), (10, 60), (14, 100), (17, 0))
    b.fcurve("sid4", (0, 0), (12, 0), (14, 30), (17, 0))
    b.dyn("wind", (0, 9), (2, 11), (4, 10), (7, 11), (8, 7), (12, 9), (15, 8), (17, 6))
    b.dyn("vib", (5, 8), (8, 6)).dyn("brass", (8, 9), (10, 11), (12, 10), (14, 12), (17, 8))
    b.dyn("bass", (0, 8), (8, 8), (14, 9), (17, 8)).dyn(PADS, (0, 4), (8, 5), (14, 8), (17, 5))
    b.dyn(["keysL1", "keysL3"], (8, 4), (14, 7), (17, 4))

    # -----------------------------------------------------------------------------------------------------------
    # O Tannenbaum, first statement (3/4), A A B A.
    # A1: the voice over the sub bass and nothing else: two parts, the most intimate moment of the region.
    # A2: a cello counter-line in contrary motion and one harp voice. B: low strings and the flugelhorn's slow
    # tenor line enter. A3: reharmonised over a descending bass (F, E-flat, D-flat).
    b = P.block("tannenbaum", 17, meter="3/4", seg=4)
    cel = place(51, (15, "Eb4:2 C4:1 Ab3:0.5 C4:0.5 Eb4:1 C4:0.5 Ab3:0.5 F4:2 Db4:1 C4:1 Eb4:1 Gb4:1"),
                (39, "C4:2 Db4:1 Eb4:1 C4:1 Ab3:1 F4:2 Db4:1 Db4:1 C4:2"))
    horn = place(51, (27, "Ab4:3 Bb4:3 G4:3 Ab4:2 Bb4:1"))
    pa2 = "Ab/C:3 Fm9:3 Bbm9:2 Eb9:1 Abadd9:2 Ab9:1"
    pb = "Db69:3 Gb69:3 Eb9:3 Fm9:2 Eb9sus4:1"
    pa3 = "Fm7:2 Db/F:1 Ab/Eb:3 Db69:2 Eb9:1 Eb9sus4:1 Abadd9:2"
    b.line("lead2", TB)
    b.line("pluckL2", cel, inst=CELLO)
    b.line("brass", horn)
    b.line("bass", "r:3 Ab1:3 F1:3 Bb1:2 Eb1:1 Ab1:3 C2:3 F1:3 Db1:2 Eb1:1 Ab1:3 "
                   "Db1:3 Gb1:3 Eb1:3 F1:2 Eb1:1 F1:3 Eb1:3 Db1:2 Eb1:1 Eb1:1 Ab1:2", inst=SUB)
    strings(b, "r:27 " + pb + " " + pa3, against=[TB, cel, horn])
    harp(b, "r:15 " + pa2 + " " + pb + " r:12", ("keysR1",), "C5", "Ab6", (6, 6), against=[TB], key="harpR")
    b.fcurve("sid8", (9, -60), (12, 60), (17, -40)).fcurve("sid5", (5, -80), (12, 60), (13, -60))
    b.fcurve("sid6", (9, 0), (12, 80), (13, 0)).fcurve("sid4", (0, -10), (9, 0), (12, 25), (17, 0))
    b.dyn("lead2", (0, 8), (3, 9), (5, 8), (8, 10), (11, 12), (13, 10), (15, 10), (17, 7))
    b.dyn("bass", (0, 7), (9, 8), (12, 9), (17, 8)).dyn("pluckL2", (5, 7), (8, 8), (13, 7), (17, 6))
    b.dyn("brass", (9, 7), (12, 9), (13, 7)).dyn(PADS, (9, 3), (12, 7), (17, 4)).dyn("keysR1", (5, 4), (12, 7), (13, 4))

    # -----------------------------------------------------------------------------------------------------------
    # Fugato on Good King Wenceslas (4/4). Subject: line 1, on a solo cello (right). Real answer in E-flat on
    # the clarinet (left) against a countersubject in eighths. Third entry on the flugelhorn (right) over a tonic
    # pedal, with the countersubject on the clarinet and a free cello bass. Then the sub bass enters with the
    # head in augmentation (half notes) under a stretto of the head: voice, clarinet (tonal answer, two beats
    # later) and flugelhorn. The bass filter opens over the augmentation. Ends on the dominant.
    b = P.block("hearth-fugato", 16)
    subj = "Ab3:1 Ab3:1 Ab3:1 Bb3:1 Ab3:1 Ab3:1 Eb3:2 F3:1 Eb3:1 F3:1 G3:1 Ab3:2 Ab3:2"
    cs = ("G3:0.5 Ab3:0.5 Bb3:0.5 Ab3:0.5 G3:0.5 Eb3:0.5 D3:1 Eb3:1 G3:1 Eb3:0.5 F3:0.5 G3:0.5 Eb3:0.5 "
          "Ab3:1.5 G3:0.5 F3:1 Bb2:1 Eb3:0.5 G3:0.5 Bb3:0.5 Ab3:0.5 G3:0.5 F3:0.5 Eb3:0.5 Db3:0.5")
    cs_ab = ("C4:0.5 Db4:0.5 Eb4:0.5 Db4:0.5 C4:0.5 Ab3:0.5 G3:1 Ab3:1 C4:1 Ab3:0.5 Bb3:0.5 C4:0.5 Ab3:0.5 "
             "Db4:1.5 C4:0.5 Bb3:1 Db4:1 C4:0.5 Eb4:0.5 C4:0.5 Ab3:0.5 C4:0.5 Bb3:0.5 Ab3:1")
    cel = " ".join([subj, cs,
                    "Ab2:2 C3:1 Eb3:1 F3:1 Eb3:1 Db3:1 Eb3:1 Db3:1 Ab2:1 G2:1 Eb2:1 Ab2:4",
                    "Ab3:0.5 C4:0.5 Eb4:1 C4:0.5 Ab3:0.5 Eb3:1 Ab3:1 C4:1 G3:0.5 Bb3:0.5 G3:0.5 Eb3:0.5 "
                    "C3:1 Eb3:1 Db3:1 Bb2:1 Eb3:2 Bb2:1 Db3:1"])
    clar = " ".join(["r:16", transpose(subj, 7).replace("Db4", "D4"), cs_ab,
                     "r:2 Eb4:1 Eb4:1 Eb4:1 F4:1 Eb4:1 Eb4:1 Ab4:2 C5:1 Bb4:1 Bb4:4"])
    horn = " ".join(["r:32", GKW_L1, "r:8 Ab3:1 Ab3:1 Ab3:1 Bb3:1 Ab3:1 Ab3:1 Eb3:2"])
    vox = "r:48 Ab5:1 Ab5:1 Ab5:1 Bb5:1 Ab5:1 Ab5:1 Eb5:2 F5:1 Eb5:1 F5:1 G5:1 Ab5:2 G5:2"
    b.line("pluckR2", cel, inst=CELLO)
    b.line("wind", clar)
    b.line("brass", horn)
    b.line("lead2", vox)
    b.line("bass", "r:32 Ab1:16 Ab1:2 Ab1:2 Ab1:2 Bb1:2 Ab1:2 Ab1:2 Eb1:4", inst=SUB)
    strings(b, "r:48 Ab:6 Eb/Bb:2 Ab:4 Eb7sus4:2 Eb7:2", against=[cel, clar, horn, vox])
    b.fcurve("sid4", (8, -10), (12, 0), (15, 110), (16, 60)).fcurve("sid8", (12, -40), (16, 120))
    b.fcurve("sid2", (4, -40), (8, 20), (16, 80)).fcurve("sid6", (8, -20), (12, 40), (16, 100))
    b.dyn("pluckR2", (0, 10), (4, 11), (5, 9), (12, 10), (16, 11)).dyn("wind", (4, 10), (8, 10), (9, 8), (12, 10), (16, 12))
    b.dyn("brass", (8, 10), (12, 11), (14, 11), (16, 12)).dyn("lead2", (12, 9), (16, 11))
    b.dyn("bass", (8, 6), (12, 8), (16, 10)).dyn(PADS, (12, 4), (16, 8))

    # -----------------------------------------------------------------------------------------------------------
    # Chorale prelude on O Tannenbaum (3/4). After the fugato's dominant: one bar of sub bass alone. Then the
    # A phrase in augmentation as a cantus firmus on the strings (SID 8, doubled detuned on SID 9), with two
    # obbligato lines in eighths built from the pickup figure (a rising fourth, a repeated note, a step): the
    # vibraphone above on the right, the voice below on the left, in imitation.
    b = P.block("hearth-prelude", 10, meter="3/4", seg=2)
    cf = "r:5 " + TB_CF
    vib = ("r:7 Eb5:0.5 Ab5:0.5 Ab5:0.5 Bb5:0.5 C6:1 Bb5:1 G5:1 C6:0.5 Bb5:0.5 Ab5:0.5 C6:0.5 Eb6:1 "
           "C6:1 Ab5:0.5 F5:0.5 Ab5:1 r:1 F5:0.5 Bb5:0.5 Bb5:0.5 C6:0.5 Db6:1 Db6:0.5 Bb5:0.5 G5:1 "
           "F5:1 Ab5:1 Eb5:0.5 Ab5:0.5 Ab5:0.5 Bb5:0.5 C6:2")
    vox = ("r:9.5 Bb3:0.5 Eb4:0.5 Eb4:0.5 F4:0.5 G4:0.5 Ab4:1.5 F4:0.5 Eb4:1 "
           "r:0.5 Ab3:0.5 Db4:0.5 Db4:0.5 Eb4:0.5 F4:0.5 F4:1.5 Eb4:0.5 Db4:1 F4:1 Eb4:0.5 Db4:0.5 Bb3:1 "
           "r:0.5 Eb3:0.5 Ab3:0.5 Ab3:0.5 Bb3:0.5 C4:1.5 Eb4:2")
    b.line("padL3", cf, inst="r02_viola")
    b.line("padL1", "r:6 Eb3:9 F3:7 Eb3:8", inst="r02_warm")
    b.line("vib", vib)
    b.line("lead2", vox)
    b.line("bass", "Ab1:6 Ab1:5 G1:1 F1:3 Db1:3 Bb1:4 Eb1:2 Eb1:2 Ab1:4", inst=SUB)
    b.fcurve("sid8", (0, -20), (6, 40), (10, 0)).fcurve("sid4", (0, 20), (2, -10), (10, 0))
    b.dyn("bass", (0, 7), (10, 7)).dyn("padL3", (1, 8), (6, 9), (10, 7)).dyn("padL1", (2, 3), (10, 3))
    b.dyn("vib", (2, 7), (6, 8), (10, 6)).dyn("lead2", (3, 6), (7, 7), (10, 6))

    # -----------------------------------------------------------------------------------------------------------
    # Quodlibet (3/4): the two carols at once.
    # a   (bars 2-5):  O Tannenbaum on the flute an octave up, Wenceslas line 1 as a waltz on the flugelhorn an
    #                  octave below. They start in octaves on the shared head and part in contrary motion. Three
    #                  parts with the sub bass.
    # a'  (bars 6-9):  inverted: Wenceslas above on the flute, Tannenbaum below on the voice; a cello in eighths
    #                  and low strings make four real parts over the bass.
    # B   (bars 10-13): the bass sings Tannenbaum's B phrase in octave 2; Wenceslas line 3 fits above it on the
    #                  flugelhorn.
    # a'' (bars 14-17): all ten SIDs. Tannenbaum on the lead (with its left/right echoes), Wenceslas on horn and
    #                  voice in octaves, a flute descant above, cello figuration, strings, two different harps,
    #                  a high drone on socket SID 10; it starts on the subdominant and passes through G-flat.
    b = P.block("quodlibet", 17, meter="3/4", seg=4)
    t5, t4, w5, w3 = octave(TB_A, 1), TB_A, octave(GKW_W1, 1), octave(GKW_W1, -1)
    flute = place(51, (2.5, "Eb5:0.5 " + t5), (15, w5),
                  (39, "F6:2 Eb6:1 Eb6:1.5 F6:0.5 Ab6:1 F6:2 Eb6:1 Db6:1 C6:2"))
    horn = place(51, (3, GKW_W1), (27, GKW_W3), (39, GKW_W1))
    vox = place(51, (14.5, "Eb4:0.5 " + t4), (39, w3))
    lead = place(51, (38.5, "Eb5:0.5 " + octave(TB_A_END, 1)))
    cel = place(51, (15, "C4:0.5 Bb3:0.5 Ab3:0.5 F3:0.5 Ab3:0.5 C4:0.5 Eb4:0.5 Db4:0.5 C4:0.5 Bb3:0.5 Ab3:0.5 C4:0.5 "
                         "Db4:0.5 F4:0.5 Bb3:0.5 Db4:0.5 Bb3:0.5 Db4:0.5 Bb3:0.5 Db4:0.5 C4:1 Eb4:1"),
                (39, "F3:0.5 Ab3:0.5 C4:0.5 Ab3:0.5 F3:0.5 Ab3:0.5 Eb3:0.5 Ab3:0.5 C4:0.5 Eb4:0.5 C4:0.5 Ab3:0.5 "
                     "Db4:0.5 Bb3:0.5 Gb3:0.5 Bb3:0.5 Bb3:0.5 Db4:0.5 Bb3:0.5 G3:0.5 Ab3:0.5 C4:0.5 Eb4:1"))
    tb_bass = ("Eb2:0.5 C2:0.5 F2:1.5 Eb2:0.5 Eb2:0.5 Db2:0.5 Db2:1.5 Db2:0.5 Db2:0.5 Bb1:0.5 Eb2:1.5 Db2:0.5 "
               "Db2:0.5 C2:0.5 C2:2")
    pa1 = "Fm7:3 Ab/Eb:3 Bbm7/Db:2 Eb9:1 Eb9:1 Abadd9:2"
    pb = "Ab:1 Db/F:2 Dbmaj7:3 Bbm7:1 Eb9:2 Ab/C:3"
    pa2 = "Dbmaj7:3 Ab/C:3 Gb69:2 Eb9:1 Eb9:1 Abadd9:2"
    b.line("wind", flute, inst="r02_flute")
    b.line("brass", horn)
    b.line("lead2", vox)
    b.line("lead", lead)
    b.line("pluckR2", cel, inst=CELLO)
    bass = [(t + "@" + SUB, d) for t, d in parse_line(
        "Ab1:3 Ab1:3 F1:3 Db1:2 Eb1:1 Eb1:1 Ab1:2 F1:3 Eb1:3 Db1:2 Eb1:1 Eb1:1 Ab1:1.5")]
    bass += [(t + "@r02_subm", d) for t, d in parse_line("Eb2:0.5 " + tb_bass)]
    bass += [(t + "@" + SUB, d) for t, d in parse_line("Db1:3 C1:3 Gb1:2 Eb1:1 Eb1:1 Ab1:2")]
    b.line("bass", bass)
    strings(b, "r:15 " + pa1 + " " + pb + " " + pa2, lo="C3", hi="Eb4", against=[flute, horn, vox, lead, cel])
    # The left harp is on keysL3 here. On keysL1 (SID 1's filter owner) the arpeggio came out with wrong pitches
    # in the tutti's render window in every context the renderer tried. keysL1 holds a soft inner pedal
    # instead: the owner voice has to sound in every window in which the other voices of its SID sound,
    # otherwise the player never routes them through the filter.
    harp(b, "r:15 " + pa1 + " " + pb + " " + pa2, ("keysL3",), "Ab4", "Eb6", (4, 6),
         against=[flute, horn, lead], key="harp")
    b.line("keysL1", "r:15 Ab4:3 Ab4:3 Ab4:2 Bb4:2 Ab4:2 Ab4:3 Ab4:4 Bb4:2 Ab4:3 Ab4:3 Ab4:3 Ab4:2 Bb4:2 Ab4:2")
    harp(b, "r:39 " + pa2, ("keysR1", "keysR3"), "Eb5", "C7", (2, 3), against=[flute, lead], key="harpR", min_beats=2)
    b.line("atmos", "r:39 Ab5:8 Bb5:2 Ab5:2", inst="r02_air")
    b.fcurve("sid4", (0, 0), (9, 20), (11, 90), (13, 60), (15, 140), (17, 40))
    b.fcurve("sid8", (5, -40), (9, 20), (13, 80), (15, 220), (17, 60)).fcurve("sid1", (5, -80), (13, 50), (15, 200), (17, 0))
    b.fcurve("sid5", (13, 0), (15, 250), (17, 0)).fcurve("sid6", (0, 0), (9, 60), (15, 160), (17, 40))
    b.fcurve("sid2", (0, 0), (9, 0), (15, 100), (17, 0))
    b.dyn("wind", (0, 8), (5, 9), (9, 9), (13, 10), (15, 11), (17, 9)).dyn("brass", (0, 9), (5, 9), (9, 10), (13, 11), (15, 13), (17, 10))
    b.dyn("lead2", (5, 9), (9, 9), (13, 11), (17, 9)).dyn("lead", (12, 11), (15, 13), (17, 10))
    b.dyn("pluckR2", (5, 7), (9, 8), (13, 9), (17, 8)).dyn("bass", (0, 8), (9, 8), (10, 10), (13, 10), (17, 8))
    b.dyn(PADS, (5, 4), (9, 6), (13, 8), (15, 10), (17, 6)).dyn("keysL3", (5, 4), (13, 6), (15, 9), (17, 5)).dyn("keysL1", (5, 4), (17, 4))
    b.dyn(["keysR1", "keysR3"], (13, 6), (15, 9), (17, 4)).dyn("atmos", (13, 4), (15, 6), (17, 3))

    # -----------------------------------------------------------------------------------------------------------
    # Coda (3/4). Wenceslas lines 3 and 4 as a waltz, reharmonised: line 3 on the clarinet, line 4 on the voice
    # (G-flat under the long B-flat, the minor subdominant under "fu-el"). Then the pivot: Jingle Bells' head is
    # three Cs, and C is the common tone of F minor 9, D-flat maj7#11 and C9. The vibraphone plays it three times
    # while the sub bass sinks F, D-flat, C. No snow motif at this join.
    b = P.block("hearth-coda", 18, meter="3/4", seg=2)
    clar = place(54, (0, GKW_W3))
    vox = place(54, (12, GKW_W4))
    vib = place(54, (31, JB_HEAD), (40, JB_HEAD), (48, "C5:1 C5:1 C5:3"))
    prog = ("Db69:1 Fm7:2 Bbm9:1 Db69:2 Gbmaj9:2 Eb9:1 Fm9:3 "
            "Eb9sus4:2 Eb9:1 Fm7:1 Gbmaj9:2 Db69:2 Bbm9:1 Eb9sus4:3 Dbm6:3 Abadd9:3 "
            "Fm9:6 Dbmaj7#11:9 C9sus4:3 C9:5.75 r:0.25")
    b.line("wind", clar)
    b.line("lead2", vox)
    b.line("vib", vib)
    b.line("bass", "Db1:1 F1:2 Bb1:1 Db1:2 Gb1:2 Eb1:1 F1:3 Eb1:3 F1:1 Gb1:2 Db1:2 Bb1:1 Eb1:3 Db1:3 Ab1:3 "
                   "F1:6 Db1:9 C1:8.75 r:0.25", inst=SUB)
    strings(b, prog, lo="Ab2", hi="Eb4", against=[clar, vox, vib])
    b.fcurve("sid8", (0, 40), (10, 0), (15, 40), (18, 100)).fcurve("sid4", (0, 20), (4, 0), (18, 0))
    b.fcurve("sid2", (0, 20), (4, -40))
    b.dyn("wind", (0, 9), (2, 10), (4, 8)).dyn("lead2", (4, 8), (6, 10), (8, 9), (10, 7))
    b.dyn("vib", (10, 7), (13, 6), (16, 7), (18, 5)).dyn("bass", (0, 8), (10, 7), (15, 8), (18, 7))
    b.dyn(PADS, (0, 5), (6, 6), (10, 4), (15, 5), (18, 6))
