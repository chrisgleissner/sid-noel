"""Region 7: Holy Night. O Holy Night in 3/4 (C, then D-flat for "Fall on your knees"), the emotional peak of the
cycle, warm rather than loud. Opens from Region 6's G13sus4, ends on Dbmaj7#11 -> C13sus4 (pivot into F)."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS  # noqa: F401
from arrange import parse_chord, midi, name

# O Holy Night (Adolphe Adam, 1847). Transcription source: the melody MIDI of flutetunes.com (E-flat, 12/8 written
# as 4/4 with one dotted-quarter pulse per beat), checked against hymnary.org's incipit 33355 66461 55321 (the
# third note of "O ho-ly" is the third degree, as in hymnals). Transposed to C. Units here are 12/8 pulses
# (dotted quarters); 4 pulses = one 12/8 bar. "q e" inside a pulse is written 0.75 + 0.25.
OHN_VERSE = (
    "r:1.75 E4:0.25 E4:1.75 E4:0.25 G4:1.75 G4:0.25 A4:0.75 A4:0.25 F4:0.75 A4:0.25 C5:2 "
    "G4:0.75 G4:0.25 E4:0.75 D4:0.25 C4:0.75 C4:0.25 E4:0.75 F4:0.25 G4:1 F4:0.75 D4:0.25 C4:2 r:4 "
    "E4:1 E4:0.75 E4:0.25 G4:1.75 G4:0.25 A4:0.75 A4:0.25 F4:0.75 A4:0.25 C5:2 "
    "G4:0.75 G4:0.25 F#4:0.75 E4:0.25 B4:1 G4:0.75 A4:0.25 B4:1 C5:0.75 B4:0.25 E4:2 r:1.75 G4:0.25 "
    "G4:1 A4:1 D4:1 G4:0.75 G4:0.25 A4:0.75 G4:0.25 C5:0.75 E4:0.25 A4:1 G4:0.75 G4:0.25 "
    "G4:1 A4:1 D4:1 G4:0.75 G4:0.25 A4:0.75 G4:0.25 C5:0.75 E4:0.25 G4:2")
OHN_REFRAIN = (
    "C5:3 B4:0.75 A4:0.25 B4:3.75 B4:0.25 D5:2.75 A4:0.25 A4:0.75 A4:0.25 C5:2 C5:1 r:0.75 C5:0.25 "
    "E5:2 D5:1.75 G4:0.25 C5:3 B4:0.75 A4:0.25 G4:3 A4:0.75 G4:0.25 G4:3.75 C5:0.25 "
    "D5:3.75 G4:0.25 E5:3 D5:0.75 D5:0.25 C5:2 B4:0.75 B4:0.25 C5:0.75 D5:0.25 C5:4")

OFF, LEN = (0, 2, 3, 5), (2, 1, 2, 1)


def _pos34(t):
    """12/8 pulse position -> 3/4 beat position. Each 12/8 bar becomes two 3/4 bars with the pulses on beats
    1 and 3 (a half note + a quarter): strong pulses on the downbeats. Inside a pulse the long-short "q e"
    becomes a dotted figure: 1.5 + 0.5 in a two-beat pulse, 0.75 + 0.25 in a one-beat pulse."""
    t = F(t)
    k = int(t)
    x = t - k
    L = LEN[k % 4]
    s = F(1, 2) if L == 2 else F(1, 4)
    base = (k // 4) * 6 + OFF[k % 4]
    if x <= F(3, 4):
        return base + x / F(3, 4) * (L - s)
    return base + (L - s) + (x - F(3, 4)) / F(1, 4) * s


def to34(text):
    out, pos = [], F(0)
    for tok in text.split():
        n, d = tok.split(":")
        a, b = _pos34(pos), _pos34(pos + F(d))
        pos += F(d)
        out.append(f"{n}:{b - a}")
    return " ".join(out)


VERSE = to34(OHN_VERSE)      # 28 bars of 3/4 = 84 beats
REFRAIN = to34(OHN_REFRAIN)  # 24 bars = 72 beats

# Harmony: warm jazz colours over Adam's progression; the refrain starts on IV (Fmaj9) instead of vi.
VERSE_PROG = ("G13sus4:3 Cmaj9:3 Cmaj9/E:3 Fmaj9:3 C69:3 Em7:3 Dm9:3 G13sus4:3 C69:3 Fmaj7#11:3 G13sus4:3 "
              "Cmaj9:3 Am9:3 Fmaj9:3 C69:3 Am9:3 Em7:3 Fmaj9:3 Cmaj9/E:3 G13sus4:3 "
              "Em7:3 G9sus4:3 Am9:3 Fmaj9:3 Cmaj9/E:3 G9sus4:3 Fmaj9:3 G13sus4:3")
REFRAIN_PROG = ("Fmaj9:3 Fmaj9/A:3 Em7:3 Cmaj9/E:3 Dm9:3 Dm11:3 Am9:3 Fmaj9:3 Cmaj9/G:3 G9sus4:3 C69/E:3 "
                "Fmaj9:3 Cmaj9/G:3 G9:3 C69:3 Am9:3 Dm9/G:3 G9sus4:3 Am9:3 Fmaj9:3 C69/G:3 G9:3 C69:3")

FLAT = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]


def tchord(sym, k):
    """Transpose a chord symbol by k semitones (root and slash bass)."""
    if sym == "r":
        return sym
    root, _, bass = parse_chord(sym)
    head = sym.split("/")[0]
    q = head[2:] if len(head) > 1 and head[1] in "#b" else head[1:]
    out = FLAT[(root + k) % 12] + q
    if "/" in sym:
        out += "/" + FLAT[(bass + k) % 12]
    return out


def tprog(prog, k):
    return " ".join(f"{tchord(t.split(':')[0], k)}:{t.split(':')[1]}" for t in prog.split())


def bars(line, a, b, bb=3):
    """Bars a..b (exclusive) of a 3/4 line."""
    s = split_at(line, a * bb)[1] if a else line
    return split_at(s, (b - a) * bb)[0] if b * bb < beats_of(line) else s


def pbars(prog, a, b, bb=3):
    out, pos = [], F(0)
    for tok in prog.split():
        d = F(tok.split(":")[1])
        if a * bb <= pos < b * bb:
            out.append(tok)
        pos += d
    return " ".join(out)


def guide(prog, lo, hi, against):
    """guide_line without major sevenths (they rub against the root in the arpeggios and the ostinato):
    a major seventh becomes the ninth or sixth nearest to it."""
    out = []
    items = [(t.split(":")[0], F(t.split(":")[1])) for t in prog.split()]
    for (n, d), (sym, _) in zip(guide_line(prog, lo, hi, against=against), items):
        if n != "r" and sym != "r":
            root = parse_chord(sym)[0]
            m = midi(n)
            if (m - root) % 12 == 11:
                m = m - 2 if m - 2 >= midi(lo) else m + 3
            n = name(m)
        out.append((n, d))
    return out


def txt(events):
    return " ".join(f"{n}:{d}" for n, d in events)


def mute(b, roles, lo, hi):
    """Silence roles between beats lo and hi (for helpers that cannot take rests)."""
    for role in roles:
        out, pos = [], F(0)
        for t, d in b.lines[role]:
            out.append(("r" if lo <= pos < hi and t != "r" else t, d))
            pos += d
        b.lines[role] = out


def build():
    global b
    M = "3/4"

    # Intro: C major arrives from Region 6's G13sus4. Slow arpeggios, the snow motif in C, a first hint of the
    # opening phrase on the vibraphone.
    INTRO = "Cmaj9:3 Fmaj7#11/C:3 Cmaj9:3 Fmaj7#11/C:3 Am9:3 Dm9:3"
    vib = "r:6 E5:2.75 E5:0.25 G5:3 r:6"
    b = P.block("hn-intro", 6, meter=M, seg=4)
    arp_keys(b, INTRO, n=3, lo="E4", hi="D5", speeds=(4, 3), against=[vib])
    pads(b, INTRO, lo="G3", hi="G4", against=[vib, "r:1 C6:5 r:7 C6:5"])
    b.line("vib", vib, human=1)
    b.line("bellL", "r:1 C6:0.5 G5:0.5 A5:4 r:12", human=1)
    b.line("bellR", "r:13 C6:0.5 G5:0.5 A5:4", human=1)
    b.line("bass", "C2:6 C2:6 A1:3 D2:3")
    b.fcurve("sid1", (0, -250), (6, -100)).fcurve("sid5", (0, -200), (6, -50)).fcurve("sid8", (0, -250), (6, -50))
    b.dyn(KEYS, (0, 5), (6, 7)).dyn(PADS, (0, 3), (6, 5)).dyn("vib", (2, 8)).dyn(["bellL", "bellR"], (0, 7))
    b.dyn("bass", (0, 7), (6, 8))

    # Verse in C: the voice sings the first phrase, the clarinet the second ("Long lay the world"), the voice
    # returns for "A thrill of hope". Thin texture: slow arpeggios and pads; guitars from the second phrase; the
    # vibraphone answers in the gap after "birth".
    v1, v2, v3 = bars(VERSE, 0, 11), bars(VERSE, 11, 19), bars(VERSE, 19, 28)
    lead2 = v1 + " r:24 " + v3
    wind = "r:33 " + v2 + " r:27"
    vib = "r:27 G5:1.5 E5:0.5 D5:1 C5:3 r:51"
    b = P.block("verse", 28, meter=M, seg=4)
    arp_keys(b, VERSE_PROG, n=3, lo="E4", hi="D5", speeds=(4, 3), against=[VERSE, vib])
    pads(b, VERSE_PROG, lo="G3", hi="G4", against=[VERSE, vib])
    arp_pair(b, VERSE_PROG, lo="C3", hi="G4")
    mute(b, ("pluckL2", "pluckR1"), 0, 33)
    b.line("lead2", lead2, human=1)
    b.line("wind", wind, human=1)
    b.line("vib", vib, human=1)
    b.line("bass", two_feel(VERSE_PROG, meter=3))
    b.fcurve("sid1", (0, -100), (11, 50), (19, 150), (28, 0)).fcurve("sid5", (0, -50), (14, 200), (28, 50))
    b.fcurve("sid8", (0, -150), (19, 150), (28, 50))
    b.dyn("lead2", (0, 8), (4, 10), (8, 9), (11, 7), (19, 9), (24, 11), (28, 9)).dyn("wind", (11, 9), (15, 11), (19, 8))
    b.dyn("vib", (9, 8)).dyn(KEYS, (0, 5), (11, 6), (19, 7), (28, 7)).dyn(PADS, (0, 4), (11, 5), (24, 7), (28, 6))
    b.dyn(["pluckL2", "pluckR1"], (11, 5), (19, 7), (28, 7)).dyn("bass", (0, 8), (28, 10))

    # First refrain in C, still inward: the flugelhorn has "Fall on your knees", the voice a guide-tone
    # counter-melody below, the dotted-eighth guitar ostinato crosses the 3/4.
    REF1_PROG = REFRAIN_PROG + " Am9:3"
    ctr = guide(REF1_PROG, "C4", "G4", against=REFRAIN)
    b = P.block("refrain", 24, meter=M, seg=4)
    arp_keys(b, REF1_PROG, n=3, lo="E4", hi="D5", speeds=(3, 2), against=[REFRAIN])
    pads(b, REF1_PROG, lo="G3", hi="G4", against=[REFRAIN])
    ostinato(b, REF1_PROG, lo="G3", hi="G4")
    b.line("brass", REFRAIN, human=1)
    b.line("lead2", ctr, human=1)
    b.line("bass", two_feel(REF1_PROG, meter=3))
    b.line("bellR", "r:54 E6:3 r:15", human=1)
    b.fcurve("sid1", (0, 0), (16, 200), (24, 0)).fcurve("sid5", (0, 50), (18, 250), (24, 0))
    b.fcurve("sid8", (0, 0), (18, 200), (24, -50))
    b.dyn("brass", (0, 9), (4, 10), (8, 11), (12, 9), (18, 11), (24, 8)).dyn("lead2", (0, 5), (18, 7), (24, 5))
    b.dyn(KEYS, (0, 7), (18, 8), (24, 6)).dyn(PADS, (0, 6), (18, 8), (24, 5)).dyn("bellR", (18, 7))
    b.dyn(["pluckL1", "pluckR2"], (0, 6), (18, 7), (24, 5)).dyn("bass", (0, 9), (18, 10), (24, 8))

    # Interlude: "Fall on your knees" in fragments, vibraphone then clarinet, then the voice in D-flat; the
    # harmony turns from C through Bbm9 (pivot) to Gbmaj9 and Gbmaj9/Ab. Snow motif in D-flat.
    IL = ("Fmaj9:3 Em7:3 Dm9:3 G13sus4:3 Cmaj9:3 Am9:3 Fmaj7#11:3 Bbm9:3 "
          "Gbmaj9:3 Fm9:3 Ebm9:3 Gbmaj9/Ab:3")
    vib = "C5:2.5 B4:0.25 A4:0.25 B4:3 D5:2.5 A4:0.5 G4:3 r:24"
    wind = "r:12 E5:2.5 D5:0.5 C5:3 B4:1.5 A4:0.5 G4:1 F4:3 r:12"
    voice = "r:24 Bb4:2.5 Ab4:0.5 Ab4:3 Gb4:1.5 F4:0.5 Eb4:1 F4:2 r:1"
    b = P.block("interlude", 12, meter=M, seg=4)
    arp_keys(b, IL, n=3, lo="C4", hi="G5", speeds=(3, 4), against=[vib, wind, voice])
    pads(b, IL, lo="G3", hi="G4", against=[vib, wind, voice])
    arp_pair(b, IL, lo="C3", hi="G4", pattern=(0, 3, 1, 2, 3, 1))
    b.line("vib", vib, human=1)
    b.line("wind", wind, human=1)
    b.line("lead2", voice, human=1)
    b.line("bellL", "r:31 Db6:0.5 Ab5:0.5 Bb5:4", human=1)
    b.line("bass", two_feel(IL, meter=3))
    b.fcurve("sid1", (0, 0), (6, -100), (12, 100)).fcurve("sid5", (0, 0), (6, -150), (12, 150))
    b.fcurve("sid8", (0, -50), (6, -150), (12, 100))
    b.dyn("vib", (0, 9)).dyn("wind", (4, 9), (6, 10), (8, 8)).dyn("lead2", (8, 9), (10, 10), (12, 9))
    b.dyn(KEYS, (0, 6), (6, 5), (12, 8)).dyn(PADS, (0, 5), (6, 4), (12, 7)).dyn("bellL", (10, 8))
    b.dyn(["pluckL2", "pluckR1"], (0, 6), (6, 5), (12, 7)).dyn("bass", (0, 8), (12, 9))

    # "A thrill of hope" in D-flat: the lead takes the tune, clarinet guide tones, ostinato and sparkle join;
    # a long crescendo into the refrain.
    T_PROG = tprog(pbars(VERSE_PROG, 19, 28), 1)
    thrill = transpose(v3, 1)
    ctr = guide(T_PROG, "F4", "C5", against=thrill)
    b = P.block("thrill", 9, meter=M, seg=3)
    arp_keys(b, T_PROG, n=3, lo="F4", hi="Eb5", speeds=(2, 3), against=[thrill])
    sparkle(b, T_PROG, against=[thrill])
    ostinato(b, T_PROG, lo="Ab3", hi="Ab4")
    pads(b, T_PROG, lo="Ab3", hi="Ab4", against=[thrill])
    b.line("lead", thrill, human=1)
    b.line("wind", ctr, human=1)
    b.line("bass", two_feel(T_PROG, meter=3))
    b.fcurve("sid1", (0, 50), (9, 250)).fcurve("sid5", (0, 100), (9, 300)).fcurve("sid8", (0, 50), (9, 250))
    b.dyn("lead", (0, 9), (6, 11), (9, 10)).dyn("wind", (0, 5), (9, 7)).dyn(KEYS, (0, 7), (9, 9))
    b.dyn(["keysL3", "keysR3"], (0, 3), (9, 5)).dyn(["pluckL1", "pluckR2"], (0, 5), (9, 8))
    b.dyn(PADS, (0, 6), (9, 8)).dyn("bass", (0, 9), (9, 10))

    # "Fall on your knees" in D-flat, the peak of the cycle: flugelhorn melody with the voice an octave below,
    # the lead joins for "O night divine"; clarinet counter-melody, guitars, sparkle, swelling strings, soft
    # brushes. Levels stay at the v4 ceiling: the peak comes from density and register, not volume.
    K_PROG = tprog(REFRAIN_PROG, 1) + " Db69:3"
    knees = transpose(REFRAIN, 1)
    lo_v = octave(knees, -1)
    lead = "r:48 " + bars(knees, 16, 24)
    ctr = txt(guide(K_PROG, "F4", "Db5", against=knees))
    b = P.block("knees", 24, meter=M, seg=4)
    arp_keys(b, K_PROG, n=3, lo="F4", hi="Eb5", speeds=(2, 3), against=[knees])
    sparkle(b, K_PROG, against=[octave(knees, 1)])
    arp_pair(b, K_PROG, lo="Db3", hi="Ab4")
    pads(b, K_PROG, lo="Ab3", hi="Ab4", against=[knees, ctr])
    b.line("brass", knees, human=1)
    b.line("lead2", lo_v, human=1)
    b.line("lead", lead, human=1)
    b.line("wind", ctr, human=1)
    b.line("bellR", "r:24 Db6:6 r:24 F6:3 r:15", human=1)
    b.line("bass", two_feel(K_PROG, meter=3))
    b.line("percL", "r:24 " + "r:1 w:1 w:1 " * 12 + "r:12")
    b.fcurve("sid1", (0, 150), (16, 300), (20, 350), (24, 100)).fcurve("sid5", (0, 200), (18, 350), (24, 100))
    b.fcurve("sid8", (0, 150), (18, 300), (24, 50))
    b.dyn("brass", (0, 10), (4, 11), (8, 12), (12, 10), (18, 12), (24, 9)).dyn("lead2", (0, 7), (18, 9), (24, 6))
    b.dyn("lead", (16, 9), (18, 11), (22, 10), (24, 8)).dyn("wind", (0, 6), (12, 8), (18, 9), (24, 6))
    b.dyn(KEYS, (0, 8), (18, 10), (24, 7)).dyn(["keysL3", "keysR3"], (0, 4), (18, 7), (24, 4))
    b.dyn(["pluckL2", "pluckR1"], (0, 7), (18, 9), (24, 6)).dyn(PADS, (0, 7), (18, 10), (24, 6))
    b.dyn("bellR", (8, 7), (18, 8)).dyn("percL", (8, 2), (16, 4), (20, 2)).dyn("bass", (0, 10), (18, 11), (24, 9))

    # Coda: "O night divine" on the vibraphone, echoed low by the voice; Dbmaj7#11 -> C13sus4 in the last two
    # bars with the snow motif in F: the pivot into Region 8.
    CODA = "Dbmaj9:3 Gbmaj9/Db:3 Dbmaj9:3 Bbm9:3 Gbmaj7#11:3 Ebm9:3 Dbmaj9/F:3 Dbmaj7#11:3 C13sus4:3"
    vib = "F5:2.5 Eb5:0.5 Db5:3 r:21"
    voice = "r:9 F4:2.5 Eb4:0.5 Db4:1.5 C4:0.5 Db4:1 Eb4:3 r:9"
    b = P.block("hn-coda", 9, meter=M, seg=3)
    arp_keys(b, CODA, n=3, lo="F4", hi="Eb5", speeds=(3, 4), against=[vib, voice])
    pads(b, CODA, lo="Ab3", hi="Ab4", against=[vib, voice])
    b.line("vib", vib, human=1)
    b.line("lead2", voice, human=1)
    b.line("bellL", "r:24 F6:0.5 C6:0.5 D6:2", human=1)
    b.line("bass", "Db2:6 Db2:3 Bb1:3 Gb1:3 Eb2:3 F1:3 Db2:3 C2:3")
    b.fcurve("sid1", (0, 50), (9, -200)).fcurve("sid5", (0, 100), (9, -150)).fcurve("sid8", (0, 50), (9, -150))
    b.dyn("vib", (0, 9)).dyn("lead2", (3, 8), (6, 7)).dyn("bellL", (8, 8)).dyn(KEYS, (0, 7), (9, 6))
    b.dyn(PADS, (0, 6), (9, 4)).dyn("bass", (0, 9), (9, 8))
