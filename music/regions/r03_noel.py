"""Region 3: Noel. The First Noel (3/4) and Hark! The Herald Angels Sing (4/4) in F major.

Character: orchestral. Strings on SID 8 (second desk on socket SID 9), a woodwind choir on the left (SIDs 2 and
3), a brass choir on the right (SIDs 6 and 7), two different harps (SIDs 1 and 5), contrabass and solo violin
in the centre (SID 4). No keyboard arpeggio bed, no guitars, no brushes.

Enters from Region 2's C9 (V of F) with C as common tone and ends on F13 (V of Region 4's B-flat) on a solo
flute. Form, voice plan and decisions: NOTES-r03.md.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, PADS, INSTRUMENTS, beats_of, octave, transpose, parse_chord, parse_line, progression, name, midi  # noqa: F401
from arrange import bass_of
from r02_hearth import place, strings, harp

# ---------------------------------------------------------------------------------------------------------------
# Region-local instruments.

# Flute whose breath chiff is a fixed noise pitch (kit's flute leaves the SID range above B5).
INSTRUMENTS["r03_flute"] = {
    "waveform": "triangle", "adsr": [3, 6, 13, 7],
    "wavetable": [{"wave": "noise", "note": "C7", "frames": 1}, {"wave": "tri", "note": "+0"}],
    "vibrato": {"depth": 0.14, "rate": 5.2, "delay": 18, "fade": 30},
    "filtertable": [{"cutoff": "6000Hz", "resonance": 0, "type": "lowpass"}],
}
# Orchestral strings on SID 8: brighter than Region 2's, with a little resonance for the swells.
INSTRUMENTS["r03_strings"] = {
    "waveform": "sawtooth", "adsr": [9, 8, 11, 10], "hard_restart": {"frames": 0},
    "vibrato": {"depth": 0.08, "rate": 4.6, "delay": 30, "fade": 60},
    "filtertable": [{"cutoff": "1700Hz", "resonance": 6, "type": "lowpass"}],
}
# The same section playing a line with repeated notes (fugue subject, hymn tune): no legato.
INSTRUMENTS["r03_section"] = {
    "waveform": "sawtooth", "adsr": [5, 8, 11, 8], "hard_restart": {"frames": 0},
    "vibrato": {"depth": 0.08, "rate": 4.8, "delay": 26, "fade": 50},
    "filtertable": [{"cutoff": "1700Hz", "resonance": 6, "type": "lowpass"}],
}
# Solo violin and cello on unfiltered voices: the classic SID string, a pulse with moving width.
INSTRUMENTS["r03_violin"] = {
    "waveform": "pulse", "pulse_width": 0.3, "adsr": [4, 7, 11, 8], "portamento": 2,
    "pulsetable": {"loop": 1, "steps": [{"set": 0.3}, {"add": 5, "frames": 45}, {"add": -5, "frames": 45}]},
    "vibrato": {"depth": 0.16, "rate": 5.4, "delay": 16, "fade": 30},
}
INSTRUMENTS["r03_cello"] = {
    "waveform": "pulse", "pulse_width": 0.36, "adsr": [4, 7, 11, 7],
    "pulsetable": {"loop": 1, "steps": [{"set": 0.36}, {"add": 3, "frames": 60}, {"add": -3, "frames": 60}]},
    "vibrato": {"depth": 0.1, "rate": 4.8, "delay": 24, "fade": 40},
}
# Choir voices on the unfiltered SIDs 3 and 7. Woodwind (left): a hollow square. Horn (right): a narrower
# pulse with a slower attack. The filtered leaders of each choir are kit's reed (SID 2) and brass (SID 6).
INSTRUMENTS["r03_wood"] = {
    "waveform": "pulse", "pulse_width": 0.5, "adsr": [3, 6, 10, 6],
    "vibrato": {"depth": 0.08, "rate": 5, "delay": 24, "fade": 30},
}
INSTRUMENTS["r03_horn"] = {
    "waveform": "pulse", "pulse_width": 0.34, "adsr": [5, 7, 10, 7],
    "vibrato": {"depth": 0.08, "rate": 4.8, "delay": 28, "fade": 40},
}
# Contrabass on SID 4 (filtered): lighter than Region 2's sub bass and an octave higher.
INSTRUMENTS["r03_bass"] = {
    "waveform": "triangle", "adsr": [4, 7, 12, 6], "hard_restart": {"frames": 0},
    "filtertable": [{"cutoff": "1000Hz", "resonance": 2, "type": "lowpass"}],
}
# Ring-modulated church bell on bellL / bellR. The source oscillator is the preceding voice of the same SID
# (pluckL1 / pluckR1), which plays a silent note a major tenth above: inharmonic sidebands, like a bell's hum.
INSTRUMENTS["r03_bell"] = {
    "waveform": "triangle", "adsr": [0, 11, 0, 11], "hard_restart": {"frames": 0}, "ring": True,
    "wavetable": [{"wave": "tri", "ring": True, "note": "+12"}, {"wave": "tri", "ring": True}],
}
# Sustained drone for socket SID 10. That SID has no filter owner, so its instruments must not carry a
# filter table (kit's pwmpad does, which sets filter mode bits the configuration does not expect).
INSTRUMENTS["r03_air"] = {
    "waveform": "pulse", "pulse_width": 0.5, "adsr": [9, 8, 12, 11], "hard_restart": {"frames": 0},
    "pulsetable": {"loop": 1, "steps": [{"set": 0.12}, {"add": 4, "frames": 120}, {"add": -4, "frames": 120}]},
    "vibrato": {"depth": 0.05, "rate": 4, "delay": 40, "fade": 60},
}

# Silent voice that only sets an oscillator's pitch: the ring source of the bells, written as ordinary notes
# so the renderer's score check sees them (a hidden `source_note` fails that check).
INSTRUMENTS["r03_mute"] = {"waveform": "triangle", "adsr": [0, 0, 0, 0], "hard_restart": {"frames": 0}}

# ---------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in F, quarter note = 1 beat.

# The First Noel (traditional English, Gilbert 1823 / Sandys 1833). Standard hymn version (D major in hymnals,
# incipit 3 2 1 2 3 4 5 6 7 1 7 6 5 6 7), transposed to F. 3/4 with an eighth-note pickup pair.
NOEL_PH = ("F4:1.5 G4:0.5 A4:0.5 Bb4:0.5 C5:2 D5:0.5 E5:0.5 F5:1 E5:1 D5:1 C5:2 D5:0.5 E5:0.5 "
           "F5:1 E5:1 D5:1 C5:1 D5:1 E5:1 F5:1 C5:1 Bb4:1")              # 7 bars
NOEL_REF = ("F4:1.5 G4:0.5 A4:0.5 Bb4:0.5 C5:2 F5:0.5 E5:0.5 D5:2 D5:1 C5:2 D5:0.5 E5:0.5 "
            "F5:1 E5:1 D5:1 C5:1 D5:1 E5:1 F5:1 C5:1 Bb4:1")             # "Noel, Noel ... King of Israel"
PICK = "A4:0.5 G4:0.5"
# 25 bars: lead-in bar with the pickup, verse (phrase twice), refrain.
NOEL = ("r:2 " + PICK + " " + NOEL_PH + " A4:2 " + PICK + " " + NOEL_PH + " A4:2 " + PICK + " " + NOEL_REF + " A4:3")
VERSE = PICK + " " + NOEL_PH + " A4:2"       # 24 beats from the pickup
REFRAIN = PICK + " " + NOEL_REF + " A4:3"    # 25 beats from the pickup

# Hark! The Herald Angels Sing (Mendelssohn 1840, arr. Cummings 1855), checked against the score on the English
# Wikipedia page (already in F). 20 bars of 4/4.
HARK_1 = "C4:1 F4:1 F4:1.5 E4:0.5 F4:1 A4:1 A4:1 G4:1 C5:1 C5:1 C5:1.5 Bb4:0.5 A4:1 G4:1 A4:2"
HARK_2 = "C4:1 F4:1 F4:1.5 E4:0.5 F4:1 A4:1 A4:1 G4:1 C5:1 G4:1 G4:1.5 E4:0.5 E4:1 D4:1 C4:2"
HARK_3 = "C5:1 C5:1 C5:1 F4:1 Bb4:1 A4:1 A4:1 G4:1"  # twice: "Joyful all ye nations rise"
HARK_4 = "D5:1 D5:1 D5:1 C5:1 Bb4:1 A4:1 Bb4:2 G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 A4:2"
HARK_5 = "D5:1.5 D5:0.5 D5:1 C5:1 Bb4:1 A4:1 Bb4:2 G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 F4:2"
HARK_B = " ".join([HARK_3, HARK_3, HARK_4, HARK_5])  # bars 9-20
HARK = " ".join([HARK_1, HARK_2, HARK_B])

# Fugue subject: the first two bars of Hark ("Hark! the herald angels sing"), and its answer at the fifth.
SUBJ = "C4:1 F4:1 F4:1.5 E4:0.5 F4:1 A4:1 A4:1 G4:1"
ANSW = "G4:1 C5:1 C5:1.5 B4:0.5 C5:1 E5:1 E5:1 D5:1"
# Countersubject in eighths, from Noel's descending "F E D C"; written against the answer (in C) ...
CS_C = ("E3:0.5 D3:0.5 C3:0.5 D3:0.5 E3:0.5 F3:0.5 E3:0.5 D3:0.5 "
        "C3:0.5 E3:0.5 G3:0.5 E3:0.5 A3:0.5 G3:0.5")                      # 7 beats, then one cadence note
# ... and against the subject (in F).
CS_F = ("A3:0.5 G3:0.5 F3:0.5 G3:0.5 A3:0.5 Bb3:0.5 A3:0.5 G3:0.5 "
        "F3:0.5 A3:0.5 C4:0.5 A3:0.5 D4:0.5 C4:0.5")

SNOW_BB = "C6:0.5 G5:0.5 A5:2.5"     # snow motif (Eb6 Bb5 C6 in D-flat) in B-flat, held


def bassline(prog, lo="C2"):
    """One bass note per chord: the chord's bass in the octave from `lo` upward."""
    return " ".join(f"r:{float(d):g}" if s == "r" else f"{name(bass_of(s, midi(lo)))}:{float(d):g}"
                    for s, d in progression(prog))


def choir(melody, prog, parts=2, floor="C3"):
    """Lower parts of a hymn-style choir: for every melody note, the next chord tones below it (close
    position), in the melody's rhythm. Returns `parts` note strings, upper part first."""
    chords, pos = [], F(0)
    for sym, d in progression(prog):
        chords.append((pos, pos + d, sym))
        pos += d
    out = [[] for _ in range(parts)]
    t = F(0)
    for tok, d in parse_line(melody):
        if tok in ("r", "~"):
            for o in out:
                o.append(f"{tok}:{float(d):g}")
            t += d
            continue
        sym = next(s for a, e, s in chords if a <= t < e)
        root, ivs, _ = parse_chord(sym)
        pcs = {(root + i) % 12 for i in ivs}
        above = midi(tok)
        used = {above % 12}
        for o in out:
            cands = [n for n in range(above - 1, midi(floor) - 1, -1) if n % 12 in pcs]
            fresh = [n for n in cands if n % 12 not in used and above - n >= 3]
            n = (fresh or cands)[0]
            used.add(n % 12)
            o.append(f"{name(n)}:{float(d):g}")
            above = n
        t += d
    return [" ".join(o) for o in out]


def with_inst(line, inst):
    return [(t if t in ("r", "~") else t + "@" + inst, d) for t, d in parse_line(line)]


BASS = "r03_bass"
STR = "r03_strings"


def build():
    # -----------------------------------------------------------------------------------------------------------
    # Dawn (3/4): out of Region 2's low C9 into high divisi strings and two harps; no bass for two bars. A
    # solo violin gives the Noel incipit (A G F) in long notes.
    b = P.block("r03-dawn", 8, meter="3/4", seg=4)
    prog = "Fmaj9:6 Bbmaj7#11:6 Dm9:3 Bbmaj9:3 Gm9:6"
    vln = "r:12 A5:2 G5:1 F5:3 r:6"
    strings(b, prog, lo="A4", hi="G6", inst=STR, against=[vln], key="r3str")
    harp(b, prog, ("keysR1", "keysR3"), "C5", "C7", (3, 4), against=[vln], key="r3harpR")
    harp(b, "r:6 " + " ".join(prog.split()[1:]), ("keysL1",), "A3", "A5", (6, 6), key="r3harpL")
    b.line("lead", vln, inst="r03_violin")
    b.line("bass", "r:6 F2:6 D2:3 Bb1:3 G2:6", inst=BASS)
    b.fcurve("sid8", (0, -200), (4, 60), (8, -40)).fcurve("sid5", (0, -150), (5, 150), (8, 0)).fcurve("sid1", (2, -100), (8, 0))
    b.dyn(PADS, (0, 3), (4, 6), (8, 4)).dyn(["keysR1", "keysR3"], (0, 4), (5, 7), (8, 5)).dyn("keysL1", (2, 4), (8, 5))
    b.dyn("lead", (4, 6), (6, 5)).dyn("bass", (2, 6), (8, 7))

    # -----------------------------------------------------------------------------------------------------------
    # The First Noel, first statement.
    # Verse phrase 1: solo flute over quiet strings, nothing else (bass from bar 5).
    # Verse phrase 2: flugelhorn on the right, a written clarinet counter-line on the left that crosses it in
    # contrary motion, one slow harp, contrabass.
    # Refrain: solo violin in the centre (its echoes left and right), clarinet inner line, strings, both harps.
    b = P.block("noel", 25, meter="3/4", seg=4)
    v1 = "C9sus4:3 Fadd9:3 F/A:3 Bbmaj7:3 F/C:3 Dm7:3 C/E:3 Bbmaj7:1 F/A:1 Gm7:1 F:3"
    v2 = "Dm9:3 F/C:3 Bbmaj9:3 F/A:3 Gm9:3 C9sus4:3 Bbmaj7:1 Am7:1 Gm7:1 C13sus4:3"
    rf = "F:3 F/A:3 Bbmaj9:3 F/C:3 Bbmaj7:3 C9sus4:3 Bbmaj7:1 F/C:1 C7:1 Fadd9:3"
    prog = " ".join([v1, v2, rf])
    flute = place(75, (2, VERSE))
    horn = place(75, (26, VERSE))
    vln = place(75, (50, REFRAIN))
    clar = place(75, (27, "D5:2 C5:1 A4:1.5 G4:0.5 E4:1 D4:1 G4:1 A4:1 A4:1 G4:0.5 F4:0.5 E4:0.5 F4:0.5 "
                          "D4:1.5 E4:0.5 F4:1 G4:1 F4:1 G4:1 D4:1 C4:1 D4:1 D4:1 F4:1 E4:1"),
                 (51, "C5:3 F4:3 Bb4:3 A4:3 D4:1.5 E4:0.5 F4:1 G4:1 F4:1 G4:1 A4:1 A4:1 G4:1 F4:3"))
    b.line("wind", _two_inst(flute, clar, 26, "r03_flute", "reed"))
    b.line("brass", horn)
    b.line("lead", vln, inst="r03_violin")
    strings(b, prog, lo="A3", hi="A4", inst=STR, against=[flute, horn, vln, clar], key="r3str")
    b.line("bass", "r:15 D2:3 E2:3 Bb2:1 A2:1 G2:1 F2:3 " + bassline(v2) + " " + bassline(rf), inst=BASS)
    harp(b, "r:27 " + v2 + " " + rf, ("keysL1", "keysL3"), "A4", "E6", (4, 6), against=[horn, vln], key="r3harpL", min_beats=2)
    # the right harp starts a bar before the violin: the violin's echo on SID 5 needs that SID's filter owner sounding
    harp(b, "r:48 C13sus4:3 " + rf, ("keysR1", "keysR3"), "F5", "C7", (2, 3), against=[vln], key="r3harpR", min_beats=2)
    b.fcurve("sid8", (0, -120), (9, 0), (17, 60), (21, 180), (25, 0)).fcurve("sid2", (0, 0), (9, -40), (17, 20))
    b.fcurve("sid6", (9, -20), (13, 80), (17, 0)).fcurve("sid1", (9, -80), (21, 100), (25, 0)).fcurve("sid5", (17, 0), (21, 200), (25, 0))
    b.dyn("wind", (0, 9), (4, 11), (8, 9), (9, 7), (17, 8), (21, 9), (25, 7)).dyn("brass", (9, 9), (13, 11), (17, 9))
    b.dyn("lead", (17, 9), (21, 11), (25, 9)).dyn(PADS, (0, 3), (9, 5), (17, 7), (21, 10), (25, 6))
    b.dyn("bass", (5, 6), (9, 8), (21, 9), (25, 8)).dyn(["keysL1", "keysL3"], (9, 4), (21, 7), (25, 5))
    b.dyn(["keysR1", "keysR3"], (16, 3), (17, 4), (21, 7), (25, 4))

    # -----------------------------------------------------------------------------------------------------------
    # Hark! The Herald Angels Sing: fugato, then the antiphonal choirs.
    # Bars 1-8: four-part fugal exposition on the first two bars of the tune. Subject in the string basses
    # (SID 8), answer on the clarinet (left), subject on the flugelhorn (right), answer on the voice (left);
    # each voice goes on with the countersubject in eighths, then a free part.
    # Bars 9-12: "Joyful, all ye nations, rise" from the woodwind choir on the left, answered from the brass
    # choir on the right, each in three real parts. Bars 13-16: the same dialogue. Bars 17-20: everyone: the
    # tune on the solo violin an octave up and in the woodwinds, a rising counter-melody in the brass choir,
    # strings, two harps, bass.
    b = P.block("hark", 20)
    v1 = " ".join([octave(SUBJ, -1), CS_C, "Bb2:1", "A2:1 D3:1 Bb2:1 C3:1 F2:1 C3:1 Bb2:1 C3:1",
                   "C3:2 A2:1 G2:1 C3:1 G2:1 A2:1 C3:1"])
    v2 = " ".join(["r:8", octave(ANSW, -1), CS_F, "E4:1", "G3:2 C4:1 G3:1 G3:1 C4:1 C4:1 E4:1"])
    v3 = " ".join(["r:16", SUBJ, octave(CS_C, 1), "Bb4:1"])
    v4 = "r:24 " + ANSW
    p3a = "F:2 F/A:1 Dm:1 Gm:1 F/C:2 C:1"
    p3b = "Dm7:2 Am:1 Bb:1 Gm:1 Dm:1 F/C:1 C7:1"
    p4a = "Bb:3 F/A:1 Gm:1 Dm:1 Gm:2"
    p4b = "C:1 C7:1 F:2 Dm:1 C/E:1 F:2"
    p5 = "Bbmaj7:3 F/A:1 Gm7:1 Dm:1 Gm7:2 C:1 C7:1 F/C:2 F:1 C7/E:1 F:2"
    h4a, h4b = "D5:1 D5:1 D5:1 C5:1 Bb4:1 A4:1 Bb4:2", "G4:1 A4:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:1 G4:1 A4:2"
    counter = "F4:2 G4:1 A4:1 Bb4:1 C5:1 D5:2 E5:2 F5:2 C5:1 Bb4:1 A4:2"
    # left choir: top on the clarinet (wind), two lower parts on lead2 and pluckL2
    ltop = place(48, (0, HARK_3), (16, h4a), (32, HARK_5))
    lprog = " ".join([p3a, "r:8", p4a, "r:8", p5])
    l2, l3 = choir(ltop, lprog.replace("r:8", "F:8"))
    # right choir: top on the flugelhorn (brass), two lower parts on vib and pluckR2
    rtop = place(48, (8, HARK_3), (24, h4b), (32, counter))
    rprog = " ".join(["F:8", p3b, "F:8", p4b, p5])
    r2, r3 = choir(rtop, rprog)
    b.line("wind", v2 + " " + ltop)
    b.line("brass", v3 + " " + rtop)
    b.line("lead2", with_inst(v4, "vox") + with_inst(l2, "r03_wood"))
    b.line("pluckL2", "r:32 " + l3, inst="r03_wood")
    b.line("vib", "r:32 " + r2, inst="r03_horn")
    b.line("pluckR2", "r:32 " + r3, inst="r03_horn")
    vln = place(80, (64, octave(HARK_5, 1)))
    b.line("lead", vln, inst="r03_violin")
    tutti = " ".join([p3a, p3b, p4a, p4b, p5])
    b.line("bass", "r:32 " + bassline(tutti), inst=BASS)
    # SID 8's filter follows padL1 (the owner voice), so padL1 plays whenever the section plays: the fugue
    # subject first, then the lowest part of the string bed.
    cap = _Cap()
    strings(cap, "r:64 " + p5, lo="A3", hi="C5", inst=STR, against=["r:32 " + x for x in (ltop, l2, l3, rtop, r2, r3)] + [vln],
            key="r3str")
    assert cap.lines["padL1"][0] == ("r", F(64))
    b.line("padL1", with_inst(v1, "r03_section") + [("r", F(32))] + cap.lines["padL1"][1:])
    b.line("padL2", cap.lines["padL2"])
    b.line("padL3", cap.lines["padL3"])
    harp(b, "r:64 " + p5, ("keysL1", "keysL3"), "A4", "F6", (4, 6), key="r3harpL", min_beats=2)
    harp(b, "r:64 " + p5, ("keysR1", "keysR3"), "F5", "C7", (2, 3), key="r3harpR", min_beats=2)
    b.fcurve("sid8", (0, -60), (8, 40), (16, 80), (18, 220), (20, 60)).fcurve("sid2", (2, -40), (8, 40), (16, 60), (20, 80))
    b.fcurve("sid6", (4, -20), (8, 40), (16, 80), (18, 160), (20, 60)).fcurve("sid1", (16, 0), (18, 150), (20, 0))
    b.fcurve("sid5", (16, 0), (18, 220), (20, 0))
    b.dyn("wind", (2, 9), (8, 10), (10, 11), (14, 11), (16, 11), (20, 10))
    b.dyn("brass", (4, 9), (8, 10), (12, 11), (16, 11), (18, 13), (20, 10)).dyn("lead2", (6, 9), (8, 9), (16, 9), (20, 8))
    b.dyn(["pluckL2"], (8, 9), (16, 9), (20, 8)).dyn(["vib", "pluckR2"], (8, 9), (16, 10), (18, 11), (20, 9))
    b.dyn("lead", (16, 10), (18, 11), (20, 9)).dyn("bass", (8, 8), (16, 9), (18, 10), (20, 8))
    b.dyn("padL1", (0, 9), (2, 10), (8, 9), (16, 6), (18, 9), (20, 6)).dyn(["padL2", "padL3"], (16, 6), (18, 9), (20, 6)).dyn(["keysL1", "keysL3", "keysR1", "keysR3"], (16, 5), (18, 8), (20, 4))

    # -----------------------------------------------------------------------------------------------------------
    # The First Noel, second statement (3/4).
    # Verse: the tune slips a major third down into D-flat (F is the common tone): a solo flute high above
    # divisi strings, no bass, no harp. The last F is held while the harmony turns back to C9.
    # Refrain: a canon at the octave, two bars apart, over a bass that descends an octave by step: solo violin
    # above (echoes left and right), flugelhorn and cello an octave below. Harps, a dominant pedal on socket
    # SID 10 and the full strings come in on the way. Where the leader has finished, it adds four free notes
    # above the follower's last phrase. A two-bar plagal close with the incipit on flute and
    # vibraphone.
    b = P.block("noel2", 21, meter="3/4", seg=4)
    pv = "Dbmaj9:3 Dbadd9:3 Db/F:3 Gbmaj7:3 Db/Ab:3 Bbm7:3 Fm7:3 Gbmaj7:1 Db/F:1 Ebm7:1 Dbadd9:2 C9sus4:1"
    pc = "F:3 C/E:2 Gm7:1 Dm7:3 Dm7:3 Bbmaj7:3 Am7:3 Gm7:3 F/C:2 C7:1 F:1 F/A:1 C7:1 Fadd9:3 Bb/F:3 Fadd9:3"
    flute = place(63, (2, transpose(PICK + " " + NOEL_PH, 8) + " F5:2"), (57, "A5:0.5 G5:0.5 F5:2"))
    lead = place(63, (26, octave(REFRAIN, 1)))
    desc = place(63, (51, "C6:1 A5:1 G5:1 F5:3"))
    foll = place(63, (32, REFRAIN))
    vib = place(63, (58.5, "A5:0.5 G5:0.5 F5:3"))
    b.line("wind", flute, inst="r03_flute")
    b.line("lead", _merge(63, lead, desc, 51), inst="r03_violin")
    b.line("brass", foll)
    b.line("pluckL2", octave(foll, -1), inst="r03_cello")
    b.line("vib", vib)
    strings(b, pv + " " + pc, lo="Ab3", hi="C5", inst=STR,
            against=[flute, lead, foll, octave(foll, -1), desc], key="r3str")
    b.line("bass", "r:27 F2:3 E2:2 G2:1 D2:6 Bb1:3 A1:3 G1:3 C2:3 F2:1 A2:1 C3:1 F2:3 F2:6", inst=BASS)
    # both harps play from the start of the canon (the violin's echoes on SIDs 1 and 5 need the filter owners)
    harp(b, "r:24 C9sus4:3 " + pc, ("keysL3",), "A4", "F6", (4, 6), against=[lead], key="r3harpL", min_beats=2)
    # keysL1 (filter owner) holds a soft pedal; an arpeggio on it fails the render check here (see NOTES-r02.md)
    b.line("keysL1", "r:24 " + "C4:3 " * 13)
    harp(b, "r:24 C9sus4:3 " + pc, ("keysR1", "keysR3"), "F5", "C7", (2, 3), against=[lead], key="r3harpR", min_beats=2)
    b.line("atmos", "r:39 C5:18 r:6", inst="r03_air")
    b.fcurve("sid8", (0, -150), (8, -60), (9, 0), (13, 100), (17, 260), (19, 80), (21, -40))
    b.fcurve("sid1", (8, -150), (13, -50), (17, 200), (21, -100)).fcurve("sid5", (8, -150), (13, 0), (17, 250), (21, -100))
    b.fcurve("sid6", (10, 0), (17, 140), (19, 40)).fcurve("sid4", (9, 0), (17, 60), (21, 0))
    b.dyn("wind", (0, 8), (4, 9), (8, 7), (19, 7), (21, 6)).dyn(PADS, (0, 3), (8, 4), (9, 6), (13, 9), (17, 13), (19, 9), (21, 4))
    b.dyn("lead", (8, 10), (13, 12), (17, 14), (19, 11)).dyn("brass", (10, 10), (13, 12), (17, 14), (19, 10))
    b.dyn("pluckL2", (10, 9), (17, 13), (19, 9)).dyn("bass", (9, 8), (13, 9), (17, 12), (19, 9), (21, 7))
    b.dyn(["keysL3", "keysR1", "keysR3"], (8, 3), (13, 6), (17, 11), (19, 6), (21, 3)).dyn("keysL1", (8, 3), (21, 3)).dyn("atmos", (13, 4), (17, 7), (19, 3))
    b.dyn("vib", (19, 7), (21, 5))

    # -----------------------------------------------------------------------------------------------------------
    # Hark!, afterglow: the opening eight bars, heard so far only as a fugue subject, now as a quiet hymn.
    # Bars 1-4 from the woodwind choir (left), bars 5-8 from the brass choir (right), three parts each, over a
    # contrabass. Bars 9-12 ("Hark! the herald angels sing, glory to the new-born King"): the tune in the
    # strings, a two-note sigh from the clarinet and from the horn at the ends of the phrases.
    b = P.block("hark2", 12)
    pa = "F:3 C:1 F:1 Dm:1 F/C:1 C:1 F/A:2 F:1 C7:1 Dm:1 C/E:1 F:2"
    pb = "F:3 C:1 F:1 Dm:1 Am:1 C:1 C:1 G/B:1 G:1 C/E:1 C/G:1 G7:1 C:1 C7:1"
    p5 = "Bbmaj7:3 F/A:1 Gm7:1 Dm:1 Ebmaj7:2 C:1 C7:1 F/C:2 Dm:1 C7/E:1 F:2"
    top1, top2 = octave(HARK_1, 1), octave(HARK_2, 1)
    l2, l3 = choir(top1, pa)
    r2, r3 = choir(top2, pb)
    b.line("wind", place(48, (0, top1), (38, "F5:1 D5:1")))
    b.line("lead2", l2 + " r:32", inst="r03_wood")
    b.line("pluckL2", l3 + " r:32", inst="r03_wood")
    b.line("brass", place(48, (16, top2), (46, "C5:1 A4:1")))
    b.line("vib", "r:16 " + r2 + " r:16", inst="r03_horn")
    b.line("pluckR2", "r:16 " + r3 + " r:16", inst="r03_horn")
    b.line("padL3", with_inst("r:32 " + HARK_5, "r03_section"))
    cap = _Cap()
    strings(cap, "r:32 " + p5, lo="F3", hi="A4", inst=STR, against=[HARK_5], key="r3str", roles=("padL1", "padL2"))
    for role, ev in cap.lines.items():
        b.line(role, ev)
    b.line("bass", bassline(pa + " " + pb + " " + p5), inst=BASS)
    b.fcurve("sid8", (8, -40), (10, 60), (12, -60)).fcurve("sid2", (0, 0), (4, 20)).fcurve("sid6", (4, 0), (8, 40), (12, 0))
    b.dyn("wind", (0, 8), (2, 9), (4, 8), (9, 6)).dyn(["lead2", "pluckL2"], (0, 7), (2, 8), (4, 7))
    b.dyn("brass", (4, 8), (6, 9), (8, 8), (11, 6)).dyn(["vib", "pluckR2"], (4, 7), (6, 8), (8, 7))
    b.dyn("padL3", (8, 8), (10, 9), (12, 7)).dyn(["padL1", "padL2"], (8, 5), (10, 6), (12, 4)).dyn("bass", (0, 7), (8, 8), (12, 7))

    # -----------------------------------------------------------------------------------------------------------
    # Coda: the orchestra dissolves. Two ring-modulated bells toll F (left) and C (right). The Noel incipit
    # passes from flute to vibraphone, the horn remembers Hark's rising fourth, the clarinet closes with "the
    # King of Israel". Then the strings alone on E-flat maj9 over F and F13, and a solo flute plays the snow
    # motif in B-flat: the dominant of Region 4.
    b = P.block("noel-coda", 11)
    prog = "Fadd9:4 Bb69/F:4 Fadd9:4 Dm9:4 Bbmaj7:4 Gm9:4 C9sus4:4 Fmaj9:4 Ebmaj9/F:4 F13sus4:4 F13:3.75 r:0.25"
    inc = "A5:0.5 G5:0.5 F5:1.5 G5:0.5 A5:0.5 Bb5:0.5 C6:2"
    flute = place(44, (2, inc), (40, SNOW_BB))
    vib = place(44, (10, octave(inc, -1)))
    horn = place(44, (18, "C4:1 F4:3"))
    clar = place(44, (25, "F5:1 C5:1 Bb4:1 A4:3"))
    b.line("wind", _two_inst(flute, clar, 24, "r03_flute", "reed", 44, switch_back=38))
    b.line("vib", vib)
    b.line("brass", horn)
    b.line("bellL", place(44, (0, "F4:8 F4:8 F4:8")), inst="r03_bell")
    b.line("bellR", place(44, (4, "C5:8 C5:8")), inst="r03_bell")
    b.line("pluckL1", place(44, (0, "A5:8 A5:8 A5:8")), inst="r03_mute")   # ring sources, silent
    b.line("pluckR1", place(44, (4, "E6:8 E6:8")), inst="r03_mute")
    strings(b, prog, lo="A3", hi="C5", inst=STR, against=[flute, vib, horn, clar], key="r3str")
    b.line("bass", "F2:8 F2:4 D2:4 Bb1:4 G2:4 C2:4 F2:4 F2:8 r:4", inst=BASS)
    b.fcurve("sid8", (0, 0), (6, -40), (9, 40), (11, -120)).fcurve("sid2", (0, 0), (11, 0))
    b.dyn(PADS, (0, 6), (6, 5), (9, 5), (11, 3)).dyn("wind", (0, 8), (6, 7), (9, 7), (11, 8)).dyn("vib", (2, 7), (4, 6))
    b.dyn("brass", (4, 6), (6, 5)).dyn(["bellL", "bellR"], (0, 7), (3, 6), (6, 5)).dyn("bass", (0, 7), (8, 6), (10, 5))


class _Cap:
    def __init__(self):
        self.lines = {}

    def line(self, role, ev, inst=None, **kw):
        ev = parse_line(ev) if isinstance(ev, str) else list(ev)
        if inst:
            ev = [(t if t in ("r", "~") or "@" in t else t + "@" + inst, d) for t, d in ev]
        self.lines[role] = ev


def _merge(total, first, second, at):
    """One line from two that do not overlap: `first` up to beat `at`, `second` from there."""
    a, b = parse_line(first), parse_line(second)
    out, pos = [], F(0)
    for t, d in a:
        if pos + d <= at:
            out.append((t, d))
        elif pos < at:
            assert t == "r", (t, pos)
            out.append((t, F(at) - pos))
        pos += d
    pos = F(0)
    for t, d in b:
        if pos >= at:
            out.append((t, d))
        elif pos + d > at:
            assert t == "r", (t, pos)
            out.append((t, pos + d - F(at)))
        pos += d
    assert sum(d for _, d in out) == total
    return " ".join(f"{t}:{float(d):g}" for t, d in out)


def _two_inst(first, second, at, inst1, inst2, total=None, switch_back=None):
    """Merge two non-overlapping lines on one voice; notes before beat `at` play inst1, later ones inst2
    (and inst1 again from `switch_back`, taken from `first`)."""
    total = total or beats_of(first)
    merged = parse_line(_merge(total, first, second, at))
    if switch_back is not None:
        tail = parse_line(_merge(total, second, first, switch_back))
        merged = parse_line(_merge(total, " ".join(f"{t}:{float(d):g}" for t, d in merged),
                                   " ".join(f"{t}:{float(d):g}" for t, d in tail), switch_back))
    out, pos = [], F(0)
    for t, d in merged:
        if t not in ("r", "~"):
            inst = inst1 if pos < at or (switch_back is not None and pos >= switch_back) else inst2
            t = t + "@" + inst
        out.append((t, d))
        pos += d
    return out
