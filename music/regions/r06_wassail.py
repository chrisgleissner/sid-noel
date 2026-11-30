"""Region 6: Wassail. God Rest Ye Merry, Gentlemen (C aeolian, opening into E-flat major at "comfort and joy")
and I Saw Three Ships (E-flat, 6/8). Character: comforting, with a very deep bass that is a melody in its own
right (octave 1, sustained triangle). Opens from Region 5's Bb13, ends on Abmaj9 -> G13sus4 (pivot into C).
Plan, decisions and review findings: NOTES-r06.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS, st  # noqa: F401
from arrange import midi, name, progression, voice_progression, bass_of, parse_line
from expr import sounding_per_chord, is_note
from instruments import INSTRUMENTS

# Material: public-domain carols, quarter note = 1 beat.

# God Rest Ye Merry, Gentlemen (traditional English, as printed in E minor: e | e b b a | g f# e d | e f# g a |
# b2. ...), transposed so that E minor becomes C aeolian. One pickup bar + 19 bars = 80 beats. This constant is
# the plain tune; GRY_SHAPED below lengthens the first note of the first two bars of each verse phrase.
GRY = ("r:3 C5:1 "
       "C5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:1 Bb4:1 C5:1 D5:1 Eb5:1 F5:1 G5:3 C5:1 "
       "C5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:1 Bb4:1 C5:1 D5:1 Eb5:1 F5:1 G5:3 G5:1 "
       "Ab5:1 F5:1 G5:1 Ab5:1 Bb5:1 C6:1 G5:1 F5:1 Eb5:1 C5:1 D5:1 Eb5:1 F5:2 Eb5:1 F5:1 "
       "G5:2 Ab5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:2 Eb5:0.5 D5:0.5 C5:1 F5:2 Eb5:1 F5:1 "
       "G5:1 Ab5:1 Bb5:1 C6:1 G5:1 F5:1 Eb5:1 D5:1 C5:3 r:1")
GRY_LO = octave(GRY, -1)
_PHRASE = "C4:1.5 G4:0.5 G4:1 F4:1 Eb4:1.5 D4:0.5 C4:1 Bb3:1 C4:1 D4:1 Eb4:1 F4:1 G4:3 "
GRY_SHAPED = "r:3 C4:1 " + _PHRASE + "C4:1 " + _PHRASE + "G4:1"       # pickup bar and the two verse phrases
GRY_P3 = split_at(split_at(GRY_LO, 52)[0], 36)[1]                     # "In Bethlehem ...", 16 beats, octave 4
GRY_CHORUS = split_at(GRY_LO, 52)[1]                                  # "O tidings of comfort and joy", 28 beats

# First statement: C minor over a lament bass, a real dominant (G7b9) before the deceptive turn to A-flat, and
# E-flat major only at "O tidings of comfort and joy". The last note (C) rests on A-flat: no tonic cadence.
GRY_PROG_A = ("G7sus4:4 "
              "Cm9:4 Cm9/Bb:4 Abmaj9:4 Gm7:4 "
              "Cm9:4 Fm9:4 Abmaj7#11:4 G7b9:4 "
              "Abmaj9:4 Eb69/G:4 Cm9:4 Bb13sus4:3 Bb9:1 "
              "Ebmaj9:4 Eb69/G:2 Fm9:2 Abmaj9:4 Bb13sus4:4 Eb69/G:2 Abmaj9:2 Bb13sus4:3 Bb9:1 Abmaj9:4")
# Second statement, after the fugato: major colours, a 4-3 suspension in the melody over Bb, a deceptive
# cadence (Bb9 -> Cm9) and a minor plagal close (Abmaj9 -> Abm6 -> Eb69).
GRY_PROG_B = ("Abmaj9:4 Eb69/G:4 Cm9:2 Abmaj9:2 Bb13sus4:3 Bb9:1 "
              "Eb69:4 Eb69/G:2 Fm9:2 Abmaj9:4 Bb13sus4:4 Eb69/G:2 Abmaj9:2 Bb13sus4:3 Bb9:1 "
              "Cm9:4 Abmaj9:4 Abm6:4 Eb69:4")

# I Saw Three Ships (traditional English; 6/8 in Ab on Wikipedia: es8 | as4 as8 bes4 c8 | es4 c8 bes4 des8 |
# c4 as8 [as4 c8 | bes4 g8 es4] [as8 bes c | bes4. as4]). Here in E-flat in true 6/8 proportions: one 6/8 bar is
# three beats, quarter = 1, eighth = 0.5. One verse = 8 bars = 24 beats.
TS_A = ("Eb5:1 Eb5:0.5 F5:1 G5:0.5 Bb5:1 G5:0.5 F5:1 Ab5:0.5 "
        "G5:1 Eb5:0.5 Eb5:1 G5:0.5 F5:1 D5:0.5 Bb4:1 Bb4:0.5")
TS_B = ("Eb5:1 Eb5:0.5 F5:1 G5:0.5 Bb5:1 G5:0.5 F5:1 Ab5:0.5 "
        "G5:1 Eb5:0.5 Eb5:0.5 F5:0.5 G5:0.5 F5:1.5 Eb5:1 r:0.5")
TS = TS_A + " " + TS_B
TS_PROG = ("Eb69:3 Eb69:1.5 Bb9sus4:1.5 Cm9:3 Bb9:3 Abmaj9:3 Eb69/G:1.5 Bb9sus4:1.5 Abmaj9:1.5 Fm9:1.5 "
           "Bb9:1.5 Eb69:1.5")
# Second statement: the harmony follows the cantus firmus in the bass (the God Rest Ye chorus notes G Ab G G F
# Eb D C in long values), so the tune is heard over first inversions and ends on C minor.
TS_PROG_CF = ("Eb69/G:3 Eb69/G:1.5 Ab69:1.5 Eb69/G:3 Ebmaj9/G:3 Ebmaj9/F:3 Eb69:3 Eb69:1.5 Abmaj9/Eb:1.5 "
              "Bb/D:1.5 Cm9:1.5 Cm11:3 Cm9:3")

M68 = "6/8"

INSTRUMENTS["r06_deepbass"] = {   # the region's identity: sustained triangle in octave 1, slow swell, long release
    "waveform": "triangle", "adsr": [6, 0, 15, 10], "pulse_width": 0.5,
    "filtertable": [{"cutoff": "1600Hz", "resonance": 2, "type": "lowpass"}],
}
INSTRUMENTS["r06_bassmel"] = {    # the same bass when it has to speak as a fugue voice: one pulse frame, faster bow
    "waveform": "triangle", "adsr": [2, 0, 15, 8], "pulse_width": 0.45,
    "wavetable": [{"wave": "pulse", "frames": 1}, {"wave": "tri"}],
    "filtertable": [{"cutoff": "1600Hz", "resonance": 2, "type": "lowpass"}],
}
INSTRUMENTS["r06_shawm"] = {      # waits' shawm: combined sawtooth+pulse waveform through the SID 2 low-pass
    "waveform": "saw+pulse", "pulse_width": 0.5, "adsr": [2, 6, 11, 6],
    "vibrato": {"depth": 0.08, "rate": 5, "delay": 20, "fade": 30},
    "filtertable": [{"cutoff": "1400Hz", "resonance": 5, "type": "lowpass"}],
}
# Pads are not legato here: a held legato note goes silent when its sustain level rises (SID envelope).
INSTRUMENTS["r06_pad"] = {k: v for k, v in INSTRUMENTS["pwmpad"].items() if k != "legato"}
INSTRUMENTS["r06_strings"] = {k: v for k, v in INSTRUMENTS["strings"].items() if k != "legato"}
INSTRUMENTS["r06_wind"] = {       # winter wind outside: low noise, slow swell (socket SID 10 only, optional)
    "waveform": "noise", "adsr": [12, 0, 8, 12],
}


def reinst(b, roles, inst):
    for r in roles:
        b.lines[r] = [(t + "@" + inst if is_note(t) and "@" not in t else t, d) for t, d in b.lines[r]]


def inst_line(text, inst):
    return " ".join(t if t.startswith(("r:", "~:")) else t.replace(":", f"@{inst}:") for t in text.split())


def rolling(b, prog, roles=("pluckL2", "pluckR1"), inst="nylon", lo="Eb3", hi="Ab4", against=(), key="rolling"):
    """6/8 broken chords shared by two guitars: the left one plays the bass (an octave above the deep bass) on
    the first pulse and a tenor note on the second, the right one two chord notes after each pulse."""
    avoid = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else None
    v = voice_progression(progression(prog), 3, midi(lo), midi(hi), start=st.get(key), avoid=avoid)
    st[key] = [x for x in v if x[2] is not None][-1][2]
    lh, rh, h = [], [], F(1, 2)
    for sym, d, notes in v:
        if notes is None:
            lh.append(("r", d)); rh.append(("r", d)); continue
        bass = name(bass_of(sym, 36))
        n1, n2, n3 = (name(x) for x in notes)
        if d == 3:
            lh += [(bass, F(3, 2)), (n1, F(3, 2))]
            rh += [("r", h), (n2, h), (n3, h), ("r", h), (n3, h), (n2, h)]
        elif d == F(3, 2):
            lh.append((bass, d)); rh += [("r", h), (n2, h), (n3, h)]
        else:
            lh.append((bass, d)); rh.append(("r", d))
    b.line(roles[0], lh, inst=inst)
    b.line(roles[1], rh, inst=inst)


def build():
    global b
    # ---------------------------------------------------------------------------------------------------------
    # Deep: E-flat arrives (Region 5 ended on Bb13) as a single Eb1 pedal, alone for two bars. Wind noise on the
    # socket SID, a high shimmer from bar 3, strings from bar 5. No snow motif (Region 5 has just played it).
    b = P.block("deep6", 6)
    arp_keys(b, "r:8 Eb69:8 Abmaj9/Eb:4 Eb69:4", n=3, lo="Eb5", hi="Bb6", speeds=(4, 3), roles=("keysL3", "keysR3"),
             key="halo6")
    pads(b, "r:16 Abmaj9/Eb:4 Eb69:4", lo="D3", hi="D4")
    reinst(b, PADS, "r06_pad")
    b.line("bass", "Eb1:16 Eb1:8", inst="r06_deepbass")
    b.line("atmos", "G3:12 r:12", inst="r06_wind")
    b.fcurve("sid1", (0, -200), (6, -50)).fcurve("sid5", (0, -200), (6, -50)).fcurve("sid8", (4, -250), (6, -100))
    b.dyn("bass", (0, 11), (6, 10)).dyn(["keysL3", "keysR3"], (2, 3), (6, 5)).dyn(PADS, (4, 2), (6, 4))
    b.dyn("atmos", (0, 3))

    # ---------------------------------------------------------------------------------------------------------
    # God Rest Ye, first statement, in C minor. Phrase 1: flugelhorn, strings and the deep bass only (lament
    # bass C Bb Ab G). Phrase 2: the bass drops to C1, a high shimmer and a vibraphone answer join. Phrase 3
    # ("In Bethlehem"): a clarinet descant. At "O tidings of comfort and joy" the harmony opens into E-flat
    # major over Eb1, the voice takes the tune and the horn moves to a rising tenor line.
    horn = (GRY_SHAPED + " " + GRY_P3 + " "
            "Eb3:2 F3:2 G3:2 Ab3:2 C4:2 Bb3:2 Ab3:2 F3:2 Bb3:2 C4:2 Bb3:3 Ab3:1 Ab3:2 C4:2")
    voice = "r:52 " + GRY_CHORUS
    vib = "r:20 r:4 r:2 Ab5:1 G5:1 G5:2 Eb5:2 B4:1 D5:1 F5:2 r:44"
    clar = "r:36 Eb5:2 C5:2 Eb5:2 Bb4:2 G5:2 F5:1 Eb5:1 C5:2 Bb4:1 Ab4:1 r:28"
    mel = [horn, voice, vib, clar]
    b = P.block("rest-ye", 20)
    pads(b, GRY_PROG_A, lo="D3", hi="D4", against=mel)
    reinst(b, PADS, "r06_pad")
    arp_keys(b, "r:20 " + " ".join(GRY_PROG_A.split()[5:]), n=3, lo="Eb5", hi="Bb6", speeds=(4, 3), against=[vib],
             min_beats=2)
    b.line("brass", horn, human=1)
    b.line("lead2", voice, human=1)
    b.line("vib", vib, human=1)
    b.line("wind", clar, human=1)
    b.line("bass", "G1:4 C2:4 Bb1:4 Ab1:4 G1:4 C1:4 F1:4 Ab1:4 G1:4 Ab1:4 G1:4 C2:4 Bb1:4 "
                   "Eb1:4 G1:2 F1:2 Ab1:4 Bb1:4 G1:2 Ab1:2 Bb1:4 Ab1:4", inst="r06_deepbass")
    b.fcurve("sid8", (0, -150), (9, -50), (13, 100), (17, 200), (20, -50)).fcurve("sid6", (0, 0), (9, 100), (13, 0))
    b.fcurve("sid1", (5, -100), (13, 100), (20, 0)).fcurve("sid5", (5, -100), (13, 150), (20, 0))
    b.dyn("brass", (0, 9), (3, 10), (5, 9), (8, 11), (9, 10), (12, 11), (13, 7), (17, 8), (20, 6))
    b.dyn("lead2", (13, 10), (15, 11), (17, 12), (20, 9)).dyn("vib", (5, 7), (9, 8)).dyn("wind", (9, 6), (13, 7))
    b.dyn(PADS, (0, 4), (9, 5), (13, 7), (17, 8), (20, 5)).dyn(["keysL1", "keysR1"], (5, 4), (13, 7), (17, 8), (20, 5))
    b.dyn("bass", (0, 10), (5, 11), (9, 10), (13, 12), (20, 10))

    # ---------------------------------------------------------------------------------------------------------
    # I Saw Three Ships, first statement: a barcarolle. The vibraphone alone over two nylon guitars and the
    # deep bass; no strings, no arpeggios. Plain harmony with a real dominant.
    prog = "Eb69:3 Eb69:3 Eb69:3 " + TS_PROG + " Eb69:3"
    vib = "r:8.5 Bb4:0.5 " + TS + " r:3"
    b = P.block("ships", 12, meter=M68, seg=4)
    rolling(b, prog, against=[vib])
    b.line("vib", vib, human=1)
    b.line("bass", "Eb1:9 Eb1:3 Eb1:1.5 Bb1:1.5 C2:3 Bb1:3 Ab1:3 G1:1.5 Bb1:1.5 Ab1:1.5 F1:1.5 Bb1:1.5 Eb1:1.5 Eb1:3",
           inst="r06_deepbass")
    b.dyn("vib", (0, 9), (5, 10), (7, 9), (9, 10), (12, 8)).dyn(["pluckL2", "pluckR1"], (0, 5), (7, 7), (12, 5))
    b.dyn("bass", (0, 10), (12, 9))

    # ---------------------------------------------------------------------------------------------------------
    # Tidings: the chorus phrase once on the vibraphone while the bass walks down from Eb1 to C1; the clarinet
    # echoes "comfort and joy" and stops on the dominant. E-flat major darkens to C minor.
    IL = "Eb69:4 Ebmaj9:3 Bb/D:1 Cm9:4 Abmaj7#11:4 Fm9:4 G7sus4:4 G7sus4:4"
    vib = "G5:2 Ab5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:4 r:16"
    clar = "r:12 Eb4:1 D4:1 C4:2 r:2 Eb4:0.5 D4:0.5 C4:1 D4:6 r:2"
    b = P.block("tidings", 7)
    pads(b, IL, lo="G3", hi="G4", against=[vib, clar])
    reinst(b, PADS, "r06_pad")
    b.line("vib", vib, human=1)
    b.line("wind", clar, human=1)
    b.line("bass", "Eb1:7 D1:1 C1:4 Ab1:4 F1:4 G1:8", inst="r06_deepbass")
    b.fcurve("sid8", (0, -100), (7, -250))
    b.dyn("vib", (0, 9), (3, 8)).dyn("wind", (3, 8), (7, 6)).dyn(PADS, (0, 4), (7, 2)).dyn("bass", (0, 11), (7, 10))

    # ---------------------------------------------------------------------------------------------------------
    # God Rest Ye, second statement. A four-voice fugato on the opening line, the bed silent: subject in the
    # deep bass alone (C minor), real answer on the horn (G minor), subject on the clarinet, answer on the lead
    # two octaves above the horn. Each voice continues with the countersubject (G:2 Bb A | G:2 Eb D in the
    # answer's key). The lead then carries "In Bethlehem" and the chorus over the whole orchestra: strings,
    # a halo above the melody, clarinet (left) and horn (right) in two real parts, the bass in octave 1.
    S_BASS = "C2:1 G2:1 G2:1 F2:1 Eb2:1 D2:1 C2:1 Bb1:1 G1:2 Bb1:1 A1:1 G1:2 Eb1:1 D1:1 C2:2 C1:2 F1:2 F1:1 Eb1:1 G1:4 G1:2 Eb1:1 Bb1:1"
    bass = (inst_line(S_BASS, "r06_bassmel") + " "
            + inst_line("Ab1:4 G1:4 C2:2 Ab1:2 Bb1:4 Eb1:4 G1:2 F1:2 Ab1:4 Bb1:4 G1:2 Ab1:2 Bb1:4 C1:4 Ab1:4 Ab1:4 Eb1:4",
                        "r06_deepbass"))
    horn = ("r:8 G3:1 D4:1 D4:1 C4:1 Bb3:1 A3:1 G3:1 F3:1 C4:2 Eb4:1 D4:1 C4:2 Ab3:1 G3:1 D4:4 Bb3:2 C4:1 Bb3:1 "
            "Eb4:3 C4:1 Bb3:2 Eb4:2 Eb4:2 C4:2 C4:3 D4:1 "
            "Bb3:2 C4:2 Bb3:2 Ab3:2 C4:2 Eb4:1 C4:1 Ab3:2 Bb3:2 Eb4:4 Ab3:2 C4:1 Bb3:1 G3:1 Bb3:1 C4:1 Eb4:1 "
            "C4:2 Eb4:2 B3:4 Bb3:4")
    clar = ("r:16 C5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:1 Bb4:1 G4:2 Bb4:1 A4:1 G4:2 Eb4:1 D4:1 "
            "C5:2 Bb4:2 Bb4:2 C5:2 G4:2 Ab4:2 Ab4:4 "
            "Bb4:2 Eb5:2 Bb4:2 C5:2 Ab4:2 G4:2 Ab4:2 C5:2 Eb5:2 C5:2 C5:2 Ab4:2 Eb5:2 D5:2 C5:2 Eb5:2 Eb5:2 F5:2 "
            "G5:3 r:0.5 Bb4:0.5")
    lead = "r:24 G5:1 D6:1 D6:1 C6:1 Bb5:1 A5:1 G5:1 F5:1 " + split_at(GRY, 36)[1] + " r:12"
    vib = "r:77 Eb5:0.5 D5:0.5 C5:2 r:8"
    mel = [lead, horn, clar, vib]
    b = P.block("rest-ye2", 22)
    pads(b, "r:32 " + GRY_PROG_B, lo="Eb3", hi="Eb4", against=mel)
    reinst(b, PADS, "r06_strings")
    arp_keys(b, "r:48 " + " ".join(GRY_PROG_B.split()[6:]), n=3, lo="C6", hi="C7", speeds=(2, 3), against=[lead],
             min_beats=2)
    b.line("bass", bass)
    b.line("brass", horn, human=1)
    b.line("wind", clar, human=1)
    b.line("lead", lead, human=1)
    b.line("vib", vib, human=1)
    b.fcurve("sid8", (8, -150), (12, 100), (17, 250), (19, 0), (22, -150)).fcurve("sid6", (0, 0), (17, 150), (22, 0))
    b.fcurve("sid1", (12, 0), (17, 250), (22, 0)).fcurve("sid5", (12, 0), (17, 250), (22, 0))
    b.dyn("bass", (0, 13), (2, 11), (8, 12), (12, 13), (18, 12), (22, 10))
    b.dyn("brass", (2, 10), (4, 9), (8, 9), (12, 10), (17, 11), (19, 8), (22, 7))
    b.dyn("wind", (4, 10), (6, 8), (8, 8), (12, 9), (17, 10), (19, 8), (22, 8))
    b.dyn("lead", (6, 9), (8, 9), (12, 10), (16, 11), (18, 9), (19, 8))
    b.dyn(PADS, (8, 4), (12, 7), (17, 9), (19, 6), (22, 4)).dyn(["keysL1", "keysR1"], (12, 6), (17, 9), (22, 4))
    b.dyn("vib", (19, 8))

    # ---------------------------------------------------------------------------------------------------------
    # I Saw Three Ships, second statement: two carols and three tempi at once. The shawm (combined waveform)
    # plays Three Ships in 6/8; the flugelhorn plays the God Rest Ye chorus in plain quarter notes against it,
    # entering one bar later; the deep bass holds the same chorus notes as a cantus firmus in long values
    # (G Ab G G F Eb D C). Both God Rest Ye lines end on C, so the major tune closes in C minor.
    shawm = inst_line(TS, "r06_shawm") + " r:6"
    horn = "r:3 " + GRY_CHORUS[:-len(" r:1")]
    b = P.block("ships2", 10, meter=M68, seg=4)
    rolling(b, TS_PROG_CF, against=[TS + " r:6", horn])
    pads(b, "r:12 " + " ".join(TS_PROG_CF.split()[5:]), lo="Eb3", hi="Eb4", against=[TS + " r:6", horn])
    reinst(b, PADS, "r06_pad")
    b.line("wind", shawm, human=1)
    b.line("brass", horn, human=1)
    b.line("bass", "G1:4.5 Ab1:1.5 G1:3 G1:3 F1:3 Eb1:6 D1:1.5 C1:7.5", inst="r06_deepbass")
    b.fcurve("sid2", (0, 50), (6, 150), (10, 0)).fcurve("sid8", (4, -150), (10, -50))
    b.dyn("wind", (0, 9), (2, 10), (4, 9), (6, 10), (8, 8)).dyn("brass", (1, 8), (6, 9), (10, 7))
    b.dyn(["pluckL2", "pluckR1"], (0, 6), (10, 5)).dyn(PADS, (4, 3), (8, 5), (10, 4)).dyn("bass", (0, 12), (10, 11))

    # ---------------------------------------------------------------------------------------------------------
    # Home: E-flat major returns over Eb1. Three Ships is heard a third time, only as fragments passed between
    # the two bells; the voice sings the last chorus line slowly and lets its final C sink to C-flat and B-flat
    # over Abmaj9 -> Abm6 -> Eb69 (minor plagal). Last two bars Abmaj9 -> G13sus4: the pivot into Region 7.
    HOME = ("Eb69:3 Eb69:3 Eb69:3 Eb69:3 Abmaj9/Eb:3 Abmaj9/Eb:3 Eb69:3 Abmaj9:3 Cm9:3 Fm9:3 Bb9:3 Bb9:3 Abmaj9:3 Abm6:3 "
            "Eb69:3 Eb69:3 Abmaj9:3 G13sus4:3")
    bell_l = "r:3 Eb6:1 Eb6:0.5 F6:1 G6:0.5 r:6 G6:1 Eb6:0.5 Eb6:1 G6:0.5 r:39"
    bell_r = "r:6 Bb6:1 G6:0.5 F6:1 Ab6:0.5 r:6 F6:1 D6:0.5 Bb5:1.5 r:24 Bb6:1 G6:0.5 F6:1.5 r:9"
    voice = "r:18 G4:1.5 Ab4:1.5 Bb4:1.5 C5:1.5 G4:3 F4:1.5 Eb4:1.5 D4:6 C4:3 B3:3 Bb3:6 r:6"
    b = P.block("home6", 18, meter=M68, seg=4)
    pads(b, HOME, lo="G3", hi="G4", against=[voice])
    reinst(b, PADS, "r06_pad")
    rolling(b, " ".join(HOME.split()[:8]) + " r:30", against=[voice])
    b.line("bellL", bell_l, human=1)
    b.line("bellR", bell_r, human=1)
    b.line("lead2", voice, human=1)
    b.line("bass", "Eb1:6 Eb1:6 Eb1:6 Eb1:3 Ab1:3 C2:3 F1:3 Bb1:6 Ab1:6 Eb1:6 Ab1:3 G1:3", inst="r06_deepbass")
    b.fcurve("sid8", (0, 0), (12, 50), (18, -150))
    b.dyn(["bellL", "bellR"], (0, 8), (6, 7), (14, 6)).dyn("lead2", (6, 9), (8, 10), (12, 8), (16, 6))
    b.dyn(PADS, (0, 5), (12, 6), (18, 3)).dyn(["pluckL2", "pluckR1"], (0, 6), (8, 4))
    b.dyn("bass", (0, 11), (14, 10), (18, 9))
