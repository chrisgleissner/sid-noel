"""Region 6: Wassail. God Rest Ye Merry, Gentlemen in a warm major-mode reharmonisation and I Saw Three Ships
with a dotted lilt (E-flat). Opens from Region 5's Bb13, ends on Abmaj9 -> G13sus4 (pivot into C for Region 7)."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS  # noqa: F401
from arrange import midi, name

# Material: public-domain carols in E-flat, quarter note = 1 beat.

# God Rest Ye Merry, Gentlemen (traditional English, as printed in E minor: e | e b b a | g f# e d | e f# g a |
# b2. ...), transposed so that E minor becomes C aeolian: the melody uses only E-flat major's notes, and every
# phrase ending (B in E minor = G here) lands on the third of E-flat. The final tonic C is harmonised as Eb6/9,
# which turns the minor tune into a major one. One pickup bar + 19 bars = 80 beats.
GRY = ("r:3 C5:1 "
       "C5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:1 Bb4:1 C5:1 D5:1 Eb5:1 F5:1 G5:3 C5:1 "
       "C5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:1 Bb4:1 C5:1 D5:1 Eb5:1 F5:1 G5:3 G5:1 "
       "Ab5:1 F5:1 G5:1 Ab5:1 Bb5:1 C6:1 G5:1 F5:1 Eb5:1 C5:1 D5:1 Eb5:1 F5:2 Eb5:1 F5:1 "
       "G5:2 Ab5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 C5:2 Eb5:0.5 D5:0.5 C5:1 F5:2 Eb5:1 F5:1 "
       "G5:1 Ab5:1 Bb5:1 C6:1 G5:1 F5:1 Eb5:1 D5:1 C5:3 r:1")
GRY_LO = octave(GRY, -1)
# First statement: diatonic jazz colours on E-flat major, plagal (Ab -> Eb) phrase endings.
GRY_PROG_A = ("Abmaj9/Bb:4 "
              "Abmaj9:2 Fm9:2 Abmaj7#11:2 Bb13sus4:2 Ebmaj9/G:2 Abmaj9:2 Ebmaj9:4 "
              "Cm9:2 Abmaj9:2 Ebmaj9/G:2 Abmaj9:2 Abmaj7#11:2 Bb13sus4:2 Ebmaj9:2 Cm9:2 "
              "Abmaj9:2 Fm9:2 Abmaj9:2 Ebmaj9/G:2 Cm9:2 Abmaj7#11:2 Bb13sus4:4 "
              "Ebmaj9:2 Abmaj9:2 Ebmaj9/G:2 Abmaj7#11:2 Abmaj7#11:4 Bb13sus4:4 "
              "Ebmaj9/G:2 Abmaj9:2 Gm7:2 Abmaj9/Bb:2 Eb69:4")
# Second statement: slash chords and a stepwise bass (Eb C, Bb G), longer Lydian colours.
GRY_PROG_B = ("Bb13sus4:4 "
              "Abmaj9:2 Ebmaj9/G:2 Cm9:2 Bb13sus4:2 Abmaj7#11:2 Abmaj9/Bb:2 Eb69:2 Eb69/G:2 "
              "Abmaj9:2 Fm9:2 Ebmaj9/G:2 Abmaj9:2 Abmaj7#11:2 Bb13sus4:2 Eb69:2 Cm9:2 "
              "Abmaj9/C:2 Fm9:2 Ebmaj9/Bb:2 Ebmaj9/G:2 Abmaj7#11:4 Bb13sus4:4 "
              "Ebmaj9:2 Abmaj9/Eb:2 Ebmaj9/G:2 Abmaj7#11:2 Fm9:2 Abmaj7#11:2 Bb13sus4:4 "
              "Ebmaj9/G:2 Abmaj9:2 Cm9:2 Abmaj9/Bb:2 Eb69:4")

# I Saw Three Ships (traditional English; 6/8 in Ab on Wikipedia: es8 | as4 as8 bes4 c8 | es4 c8 bes4 des8 |
# c4 as8 [as4 c8 | bes4 g8 es4] [as8 bes c | bes4. as4]). Here in E-flat, one dotted-quarter pulse = 1 beat and
# the 6/8 "quarter + eighth" becomes a dotted eighth + sixteenth (0.75 + 0.25): a dotted lilt, no triplets.
# One verse = 16 beats; the last sixteenth is the pickup into the next verse.
TS1 = ("Eb5:0.75 Eb5:0.25 F5:0.75 G5:0.25 Bb5:0.75 G5:0.25 F5:0.75 Ab5:0.25 "
       "G5:0.75 Eb5:0.25 Eb5:0.75 G5:0.25 F5:0.75 D5:0.25 Bb4:0.75 Bb4:0.25")
TS2 = ("Eb5:0.75 Eb5:0.25 F5:0.75 G5:0.25 Bb5:0.75 G5:0.25 F5:0.75 Ab5:0.25 "
       "G5:0.75 Eb5:0.25 Eb5:0.5 F5:0.25 G5:0.25 F5:1 Eb5:0.75")
TS = TS1 + " " + TS2 + " Bb4:0.25"      # verse with the pickup into the next verse
TS_END = TS1 + " " + TS2 + " r:0.25"    # last verse
TS_PROG_A = "Eb69:2 Abmaj9:2 Cm9:2 Bb9:2 Eb69:2 Abmaj9:2 Cm9:2 Bb9sus4:1 Eb69:1"
TS_PROG_B = "Eb69/G:2 Abmaj7#11:2 Fm9:2 Bb13:2 Cm9:2 Abmaj9:2 Fm9:2 Bb9sus4:1 Ebmaj9:1"

SNOW = "Eb6:0.5 Bb5:0.5 C6"           # snow motif in E-flat (duration of C6 appended)
SNOW_C = "C6:0.5 G5:0.5 A5"           # the snow motif in C, over the pivot chord G13sus4
JINGLE = "G5:1 G5:1 G5:2"             # "jingle bells" head, E-flat

EB_SCALE = {3, 5, 7, 8, 10, 0, 2}


def third_below(line, scale=EB_SCALE):
    """Diatonic third below every note (parallel thirds in the key)."""
    out = []
    for tok in line.split():
        n, d = tok.split(":")
        if n in ("r", "~"):
            out.append(tok); continue
        m, steps = midi(n), 0
        while steps < 2:
            m -= 1
            if m % 12 in scale:
                steps += 1
        out.append(f"{name(m)}:{d}")
    return " ".join(out)


def build():
    global b
    # Snow: E-flat arrives (Region 5 ended on Bb13). Slow arpeggios, the snow motif, a pedal bass.
    SNOW_PROG = "Eb69:4 Abmaj9/Eb:4 Eb69:4 Abmaj7#11/Eb:4"
    b = P.block("snow6", 4)
    arp_keys(b, SNOW_PROG, speeds=(3, 4))
    pads(b, SNOW_PROG, against=["r:2 Eb6:0.5 Bb5:0.5 C6:13"])
    b.line("bellL", f"r:2 {SNOW}:4.5 r:8.5", human=1)
    b.line("bellR", f"r:10 {SNOW}:5", human=1)
    b.line("bass", "Eb2:4 r:4 Eb2:4 r:4")
    b.fcurve("sid1", (0, -250), (4, -100)).fcurve("sid5", (0, -200), (4, 0)).fcurve("sid8", (0, -250), (4, 0))
    b.dyn(KEYS, (0, 6), (4, 8)).dyn(PADS, (0, 4), (4, 6)).dyn(["bellL", "bellR"], (0, 8), (4, 7))
    b.dyn("bass", (0, 8), (4, 9))

    # God Rest Ye, first statement: the voice sings the tune low and warm; guitars join for the chorus; the
    # clarinet answers with guide tones; the vibraphone closes with the Jingle Bells head.
    b = P.block("rest-ye", 20)
    counter = guide_line(GRY_PROG_A, "Bb4", "F5", against=GRY_LO)
    wind = [("r", F(32))] + _from(counter, 32)
    arp_keys(b, GRY_PROG_A, speeds=(3, 4), against=[GRY_LO])
    pads(b, GRY_PROG_A, lo="Ab3", hi="Ab4", against=[GRY_LO])
    b.line("lead2", GRY_LO, human=1)
    b.line("wind", wind, human=1)
    b.line("bass", two_feel(GRY_PROG_A, approach=0.4))
    arp_pair(b, GRY_PROG_A)
    mute(b, ("pluckL2", "pluckR1"), 0, 48)
    b.line("vib", f"r:76 {JINGLE}", human=1)
    b.fcurve("sid1", (0, -100), (8, 100), (16, 200), (20, 0)).fcurve("sid5", (0, -50), (12, 250), (20, 50))
    b.fcurve("sid8", (0, -150), (12, 200), (20, 0))
    b.dyn("lead2", (0, 9), (4, 10), (8, 9), (12, 11), (16, 12), (20, 9)).dyn("wind", (8, 6), (16, 8), (20, 6))
    b.dyn(KEYS, (0, 7), (12, 9), (20, 7)).dyn(PADS, (0, 4), (12, 7), (20, 5)).dyn("bass", (0, 9), (20, 10))
    b.dyn(["pluckL2", "pluckR1"], (12, 6), (16, 8), (20, 6)).dyn("vib", (18, 8), (20, 8))

    # I Saw Three Ships: a bar of dotted guitar ostinato, then four verses with the tune passed around:
    # vibraphone (thin), lead with the voice in parallel thirds, flugelhorn on the reharmonisation with bells,
    # bells and clarinet together over the sparkle layer.
    prog = ("Ebmaj9:4 " + TS_PROG_A + " " + TS_PROG_A + " " + TS_PROG_B + " " + TS_PROG_A)
    b = P.block("ships", 17)
    arp_keys(b, prog, speeds=(2, 3), against=[TS])
    sparkle(b, "r:52 " + TS_PROG_A, against=[TS])
    ostinato(b, prog)
    pads(b, "r:4 " + " ".join(prog.split()[1:]), against=[TS])
    b.line("vib", "r:3.75 Bb4:0.25 " + TS + " r:48", human=1)
    b.line("lead", "r:20 " + TS + " r:32", human=1)
    b.line("lead2", "r:20 " + third_below(TS) + " r:32", human=1)
    b.line("brass", "r:36 " + octave(TS, -1) + " r:16", human=1)
    b.line("bellR", "r:40 Bb5:0.75 G5:0.25 F5:0.75 Ab5:0.25 r:6 " + "Bb5:0.75 G5:0.25 F5:0.75 Ab5:0.25 r:18", human=1)
    b.line("bellL", "r:52 " + TS_END, human=1)
    b.line("wind", "r:52 " + octave(TS_END, -1), human=1)
    b.line("bass", "Eb2:4 " + _ts_bass(" ".join(prog.split()[1:])))
    b.line("percR", "r:20 " + "z:0.75 z:0.25 r:1 " * 16 + "r:16", human=1)
    b.fcurve("sid1", (0, 0), (9, 200), (13, 300), (17, 50)).fcurve("sid5", (0, 50), (13, 300), (17, 0))
    b.fcurve("sid8", (0, -50), (13, 250), (17, 0))
    b.dyn("vib", (0, 9), (5, 10)).dyn("lead", (5, 9), (7, 11), (9, 9)).dyn("lead2", (5, 6), (9, 7))
    b.dyn("brass", (9, 9), (11, 11), (13, 9)).dyn(["bellL", "bellR"], (9, 7), (13, 9), (17, 7))
    b.dyn("wind", (13, 7), (17, 8)).dyn(KEYS, (0, 6), (9, 8), (13, 9), (17, 7))
    b.dyn(["pluckL1", "pluckR2"], (0, 8), (5, 6), (13, 8), (17, 6)).dyn(["keysL3", "keysR3"], (13, 4), (17, 6))
    b.dyn(PADS, (1, 3), (9, 6), (17, 5)).dyn("percR", (5, 2), (9, 4), (13, 3)).dyn("bass", (0, 9), (17, 9))

    # Interlude: "O tidings of comfort and joy" developed in fragments passed between vibraphone and clarinet over
    # Lydian colours, with space; the snow motif before the second God Rest Ye.
    IL_PROG = "Abmaj7#11:4 Ebmaj9/G:4 Fm9:4 Bb13sus4:4 Ebmaj9/G:2 Abmaj9:2 Cm9:2 Abmaj9/Bb:2 Abmaj7#11:4 Bb13sus4:4"
    vib = "G5:2 Ab5:1 G5:1 G5:1 F5:1 Eb5:1 D5:1 r:8 G5:1 Ab5:1 Bb5:1 C6:1 G5:1 F5:1 Eb5:1 D5:1 r:8"
    wind = "r:8 C5:2 Eb5:0.5 D5:0.5 C5:1 F4:2 Eb4:1 F4:1 r:8 C5:4 Bb4:2 Ab4:1 G4:1"
    b = P.block("tidings", 8)
    arp_keys(b, IL_PROG, speeds=(3, 2), against=[vib, wind])
    pads(b, IL_PROG, against=[vib, wind])
    b.line("vib", vib, human=1)
    b.line("wind", wind, human=1)
    b.line("bellL", f"r:25 {SNOW}:3 r:3", human=1)
    b.line("bass", two_feel(IL_PROG, approach=0.6))
    arp_pair(b, IL_PROG, pattern=(0, 3, 1, 2, 3, 1))
    b.fcurve("sid1", (0, 100), (4, -50), (8, 50)).fcurve("sid5", (0, 150), (4, -100), (8, 100))
    b.fcurve("sid8", (0, 100), (4, -100), (8, 0))
    b.dyn("vib", (0, 9), (8, 9)).dyn("wind", (0, 9), (6, 10), (8, 8)).dyn(KEYS, (0, 8), (4, 6), (8, 7))
    b.dyn(PADS, (0, 6), (4, 4), (8, 6)).dyn(["pluckL2", "pluckR1"], (0, 7), (4, 5), (8, 7)).dyn("bellL", (6, 8))

    # God Rest Ye, second statement, reharmonised over a descending bass. The tune is passed: flugelhorn (phrase 1),
    # vibraphone (phrase 2), lead (phrase 3), lead with the voice an octave below (chorus). Three Ships heads in
    # the bells answer during the held notes; guide tones on the clarinet; dotted ostinato and sparkle.
    b = P.block("rest-ye2", 20)
    brass = split_at(GRY_LO, 20)[0] + " r:60"
    vibm = "r:20 " + split_at(split_at(GRY, 36)[0], 20)[1] + " r:44"
    leadm = "r:36 " + split_at(split_at(GRY_LO, 52)[0], 36)[1] + " r:28"
    chorus = split_at(GRY, 52)[1]
    leadm = split_at(leadm, 52)[0] + " " + chorus
    lead2 = "r:52 " + octave(chorus, -1)
    mel_all = [brass, vibm, leadm]
    bells = ("r:17 Bb5:0.25 Eb6:0.75 Eb6:0.25 F6:0.75 G6:1 r:13 "
             "Bb5:0.25 Eb6:0.75 Eb6:0.25 F6:0.75 G6:1 r:44")
    arp_keys(b, GRY_PROG_B, speeds=(2, 3), against=mel_all)
    sparkle(b, GRY_PROG_B, against=[octave(GRY, 0)])
    ostinato(b, GRY_PROG_B)
    pads(b, GRY_PROG_B, lo="Ab3", hi="Ab4", against=mel_all)
    b.line("brass", brass, human=1)
    b.line("vib", vibm, human=1)
    b.line("lead", leadm, human=1)
    b.line("lead2", lead2, human=1)
    b.line("bellR", bells, human=1)
    gl = guide_line(GRY_PROG_B, "Eb4", "Bb4", against=GRY_LO)
    b.line("wind", _wind2(gl))
    b.line("bass", two_feel(GRY_PROG_B, approach=0.5))
    b.line("percL", "r:48 " + "r:1 w:1 r:1 w:1 " * 7 + "r:4")
    b.fcurve("sid1", (0, 0), (8, 200), (16, 300), (20, 50)).fcurve("sid5", (0, 50), (12, 300), (17, 350), (20, 50))
    b.fcurve("sid8", (0, 0), (12, 250), (17, 300), (20, 0))
    b.dyn("brass", (0, 9), (3, 11), (5, 9)).dyn("vib", (5, 10), (9, 10)).dyn("lead", (9, 9), (13, 11), (17, 12), (20, 9))
    b.dyn("lead2", (13, 7), (17, 9), (20, 7)).dyn("bellR", (4, 7), (9, 7)).dyn("wind", (0, 6), (8, 7), (12, 5))
    b.dyn(KEYS, (0, 7), (13, 9), (17, 10), (20, 8)).dyn(["keysL3", "keysR3"], (0, 3), (13, 6), (20, 4))
    b.dyn(["pluckL1", "pluckR2"], (0, 5), (13, 8), (20, 6)).dyn(PADS, (0, 5), (13, 8), (17, 9), (20, 6))
    b.dyn("percL", (12, 2), (17, 4), (20, 2)).dyn("bass", (0, 9), (17, 11), (20, 9))

    # Three Ships again, two verses: lead with the voice in thirds on the reharmonisation; then the bells alone
    # with the clarinet singing the God Rest Ye chorus line against it.
    prog = TS_PROG_B + " " + TS_PROG_A
    gry_ctr = "G4:2 Ab4:1 G4:1 G4:1 F4:1 Eb4:1 D4:1 C4:2 Eb4:1 D4:1 C4:4"   # 16 beats: "O tidings of comfort ..."
    b = P.block("ships2", 8)
    arp_keys(b, prog, speeds=(2, 3), against=[TS, gry_ctr])
    ostinato(b, prog)
    pads(b, prog, against=[TS, "r:16 " + gry_ctr])
    b.line("lead", TS + " r:16", human=1)
    b.line("lead2", third_below(TS) + " r:16", human=1)
    b.line("bellL", "r:16 " + TS_END, human=1)
    b.line("wind", "r:16 " + gry_ctr, human=1)
    b.line("bass", _ts_bass(prog))
    b.line("percR", "z:0.75 z:0.25 r:1 " * 8 + "r:16", human=1)
    b.fcurve("sid1", (0, 200), (8, 0)).fcurve("sid5", (0, 250), (8, 0)).fcurve("sid8", (0, 200), (8, -50))
    b.dyn("lead", (0, 10), (3, 11), (4, 9)).dyn("lead2", (0, 7), (4, 6)).dyn("bellL", (4, 8), (8, 8))
    b.dyn("wind", (4, 8), (6, 9), (8, 7)).dyn(KEYS, (0, 8), (8, 6)).dyn(["pluckL1", "pluckR2"], (0, 7), (8, 5))
    b.dyn(PADS, (0, 6), (8, 5)).dyn("percR", (0, 3), (4, 2)).dyn("bass", (0, 9), (8, 8))

    # Home: the last God Rest Ye phrase slowly on the voice, Three Ships head in the bells, then Abmaj9 -> G13sus4
    # with the snow motif in C: the pivot into Region 7.
    END_PROG = "Ebmaj9:4 Abmaj9/Eb:4 Ebmaj9:4 Cm9:4 Abmaj9:4 Fm9:4 Abmaj9:4 G13sus4:4"
    voice = "G4:2 Ab4:1 Bb4:1 C5:4 G4:1 F4:1 Eb4:1 D4:1 C4:4 r:16"
    bells = "r:16 Eb6:0.75 Eb6:0.25 F6:0.75 G6:0.25 Bb6:0.75 G6:0.25 F6:0.75 Ab6:0.25 r:4 " + f"r:5 {SNOW_C}:2"
    b = P.block("home6", 8)
    arp_keys(b, END_PROG, speeds=(3, 4), against=[voice])
    pads(b, END_PROG, against=[voice])
    b.line("lead2", voice, human=1)
    b.line("bellL", bells, human=1)
    b.line("vib", f"r:9 {SNOW}:2 r:20", human=1)
    b.line("bass", "Eb2:4 Eb2:4 Eb2:2 Bb1:2 C2:4 Ab1:4 F1:4 Ab1:4 G1:4")
    b.fcurve("sid1", (0, 0), (8, -200)).fcurve("sid5", (0, 50), (8, -150)).fcurve("sid8", (0, 0), (8, -150))
    b.dyn("lead2", (0, 9), (2, 10), (4, 7)).dyn("bellL", (4, 8), (8, 8)).dyn("vib", (2, 7))
    b.dyn(KEYS, (0, 7), (8, 6)).dyn(PADS, (0, 6), (6, 5), (8, 4)).dyn("bass", (0, 9), (8, 8))


def mute(b, roles, lo, hi):
    """Silence the given roles between beats lo and hi (helpers like arp_pair cannot take rests)."""
    for role in roles:
        out, pos = [], F(0)
        for t, d in b.lines[role]:
            out.append(("r" if lo <= pos < hi and t != "r" else t, d))
            pos += d
        b.lines[role] = out


def _from(events, skip):
    """Events of a (note, beats) list from beat `skip` on (cut on a boundary)."""
    out, pos = [], F(0)
    for n, d in events:
        if pos >= skip:
            out.append((n, d))
        pos += d
    return out


def _tail_prog(prog, skip):
    """The progression text from beat `skip` on (cut on a chord boundary)."""
    out, pos = [], F(0)
    for tok in prog.split():
        d = F(tok.split(":")[1])
        if pos >= skip:
            out.append(tok)
        pos += d
    return " ".join(out)


def _wind2(gl):
    """Guide-tone counter-melody for the first three phrases of the second God Rest Ye (bars 0-12)."""
    out, pos = [], F(0)
    for n, d in gl:
        out.append((n if pos < 48 else "r", d))
        pos += d
    return out


def _ts_bass(prog):
    """Bass for the dotted Three Ships verses: root on the beat, fifth on the sixteenth pickup feel."""
    out = []
    for tok in prog.split():
        sym, d = tok.split(":")
        d = F(d)
        r = bass_of(sym, 31)
        if d >= 2:
            fifth = r + 7 if r + 7 <= 45 else r - 5
            out.append(f"{name(r)}:1.5 {name(fifth)}:{d - F(3, 2)}")
        else:
            out.append(f"{name(r)}:{d}")
    return " ".join(out)
