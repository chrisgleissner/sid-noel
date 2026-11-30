"""Region 7: Holy Night. O Holy Night in an even 12/8 (written as 6/8 bars of three beats), the emotional peak
of the cycle. A recital (one voice, one piano) grows through a fugato into an orchestral "Fall on your knees"
in E-flat. Opens in C from Region 6's G13sus4, ends on Dbmaj7#11 -> C13sus4 (pivot into F for Region 8).
Plan, decisions and review findings: NOTES-r07.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS, st  # noqa: F401
from arrange import parse_chord, midi, name, progression, voice_progression, bass_of, parse_line
from expr import sounding_per_chord, is_note
from instruments import INSTRUMENTS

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

HALO = ("keysL3", "keysR1")   # arpeggio halo; voice 1 (keysL1) stays silent, see NOTES-r07.md
M = "6/8"   # one bar = two dotted-quarter pulses = three beats


def _pos68(t):
    """12/8 pulse position -> beat position. Every pulse lasts 1.5 beats; the source's "q e" (0.75 + 0.25 of a
    pulse) becomes 1 + 0.5 beats, the exact 2:1 of compound time. All results are multiples of 1/2 beat."""
    t = F(t)
    k = int(t)
    x = t - k
    base = F(3, 2) * k
    return base + x * F(4, 3) if x <= F(3, 4) else base + 1 + (x - F(3, 4)) * 2


def to68(text):
    out, pos = [], F(0)
    for tok in text.split():
        n, d = tok.split(":")
        a, e = _pos68(pos), _pos68(pos + F(d))
        pos += F(d)
        out.append(f"{n}:{e - a}")
    return " ".join(out)


VERSE = to68(OHN_VERSE)      # 28 bars = 84 beats
REFRAIN = to68(OHN_REFRAIN)  # 24 bars = 72 beats

# Region-local instruments.
INSTRUMENTS["r07_cbass"] = {      # concert double bass: sustained triangle, slow bow, long release
    "waveform": "triangle", "adsr": [5, 0, 15, 9], "pulse_width": 0.45,
    "filtertable": [{"cutoff": "1600Hz", "resonance": 2, "type": "lowpass"}],
}
INSTRUMENTS["r07_ringbell"] = {   # tower bell: triangle ring-modulated by the voice before it on the same SID
    "waveform": "triangle", "ring": True, "adsr": [0, 12, 0, 12],
}
INSTRUMENTS["r07_carrier"] = {    # silent oscillator: modulator for the ring bell, master for the sync voice
    "waveform": "triangle", "adsr": [0, 0, 0, 0],
}
INSTRUMENTS["r07_sync"] = {       # hard-synced sawtooth: its own pitch only changes the vowel, the master sets the note
    "waveform": "sawtooth", "sync": True, "adsr": [6, 6, 12, 9], "portamento": 8,
    "filtertable": [{"cutoff": "1500Hz", "resonance": 7, "type": "lowpass"}],
}
INSTRUMENTS["r07_strings"] = {    # string section for the climax: brighter and more resonant than "strings"
    "waveform": "sawtooth", "adsr": [9, 8, 12, 10], "hard_restart": {"frames": 0},
    "vibrato": {"depth": 0.08, "rate": 4.6, "delay": 30, "fade": 60},
    "filtertable": [{"cutoff": "1200Hz", "resonance": 8, "type": "lowpass"}],
}

# Pads are not legato here: a held legato note goes silent when its sustain level rises (SID envelope), so every
# chord is bowed again and takes the level of its own attack.
INSTRUMENTS["r07_pad"] = {k: v for k, v in INSTRUMENTS["pwmpad"].items() if k != "legato"}

# The piano re-gates every note (hard restart), so each note takes the level of its own attack.
INSTRUMENTS["r07_piano"] = {**INSTRUMENTS["ep"], "hard_restart": {"frames": 2, "test": True}}
# SID 1's filter belongs to voice 1 (keysL1). Written notes and arpeggios on that voice made the SIDWave player
# unstable in this region, so voice 1 only holds one silent note per section, which keeps the filter configured.
INSTRUMENTS["r07_own"] = {"waveform": "triangle", "adsr": [0, 0, 0, 0],
                          "filtertable": [{"cutoff": "2000Hz", "resonance": 4, "type": "lowpass"}]}
INSTRUMENTS["r07_halo"] = {k: v for k, v in INSTRUMENTS["pwmpad"].items() if k not in ("legato", "filtertable")}


def own(b):
    n = int(b.beats // (3 * b.seg))
    rest_ = b.beats - n * 3 * b.seg
    # A quarter-beat attack per section is enough to configure the filter; a held note would count as a
    # semitone clash against every B and D-flat of the section in the score checks (it is silent either way).
    seg = [("C4", F(1, 4)), ("r", F(3 * b.seg) - F(1, 4))]
    b.line("keysL1", seg * n + ([("C4", F(1, 4)), ("r", rest_ - F(1, 4))] if rest_ else []), inst="r07_own")


# Harmony. The verse keeps Adam's functions (real dominants, the turn to E minor through B7b9); the refrain
# starts on vi as in the original. The first refrain ends deceptively on A minor, where the fugato begins.
VERSE_PROG = ("Cmaj9:3 Cmaj9:3 Cmaj9/E:3 Fmaj9:3 C69:3 Em7:3 Dm9:3 G9:3 C69:3 Fmaj9/C:3 G9sus4:3 "
              "Cmaj9:3 Am9:3 Fmaj9:3 C69/E:3 Em9:3 Am9:3 B7b9:3 Em7:3 G9sus4:3 "
              "G9:3 G13:3 C69/E:3 Am9:3 Dm11:3 G13:3 C69/E:3 G13sus4:3")
REF1_PROG = ("Am9:3 Fmaj7#11:3 Em9:3 Cmaj9/E:3 Dm9:3 G9sus4:3 Am9:3 Fmaj9:3 Cmaj9/G:3 G9:3 C69:3 Am9:3 "
             "G13sus4:3 G9:3 C69:3 Am9:3 G13sus4:3 G9:3 Cmaj9:3 Fmaj9:3 C69/G:3 G9:3 Am9:3 Am9:3")
# The climax in E-flat: secondary dominants (C9, F9/A), cadential six-four, a deceptive turn, iv minor, the
# dominant with its flat ninth, and the arrival on the tonic under the top note.
K_PROG = ("Cm9:3 Abmaj7#11:3 Gm9:3 C9:3 Fm9:3 Fm9/Eb:3 Cm9:3 F9/A:3 Eb/Bb:3 Bb9:3 Cm9:3 Abmaj7#11:3 "
          "Abmaj9/Bb:3 Bb13:3 Eb69/G:3 Abm69:3 Bb13sus4:3 Bb9:1.5 Bb7b9:1.5 Ebadd9:3 Ab69/Eb:3 Eb/Bb:3 Bb9:3 "
          "Eb69:3 Eb69:3")


def J(*bars_):
    """Join bars of three beats, checking each bar's length."""
    for i, t in enumerate(bars_):
        if beats_of(t) != 3:
            raise ValueError(f"bar {i} ({t}) has {beats_of(t)} beats")
    return " ".join(bars_)


def bars(line, a, b, bb=3):
    """Bars a..b (exclusive) of a line in three-beat bars."""
    s = split_at(line, a * bb)[1] if a else line
    return split_at(s, (b - a) * bb)[0] if (b - a) * bb < beats_of(s) else s


def reinst(b, roles, inst):
    """Give the written notes of some roles another instrument (for helpers that take none)."""
    for r in roles:
        b.lines[r] = [(t + "@" + inst if is_note(t) and "@" not in t else t, d) for t, d in b.lines[r]]


def piano(b, prog, roles=("keysL3", "keysR1"), inst="r07_piano", lo="D3", hi="E4", against=(), sparse=(), flow=False,
          lh_over=None, key="piano"):
    """The accompanist: Adam's 12/8 broken chords as two hands. Left hand: the bass on the first pulse and a
    tenor note on the second; right hand: two chord notes after each pulse. `prog` covers the whole block
    (rests allowed); sparse bars have one group only; lh_over replaces the left hand in given bars."""
    avoid = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else None
    v = voice_progression(progression(prog), 3, midi(lo), midi(hi), start=st.get(key), avoid=avoid)
    st[key] = [x for x in v if x[2] is not None][-1][2]
    lh, rh, pos = [], [], F(0)
    h = F(1, 2)
    for sym, d, notes in v:
        bar = int(pos // 3)
        pos += d
        if notes is None:
            lh.append(("r", d)); rh.append(("r", d)); continue
        bass = name(bass_of(sym, 36))
        n1, n2, n3 = (name(x) for x in notes)
        if d == 3:
            if lh_over and bar in lh_over:
                lh += parse_line(lh_over[bar])
            elif bar in sparse:
                lh.append((bass, F(3)))
            else:
                lh += [(bass, F(3, 2)), (n1, F(3, 2))]
            if bar in sparse:
                rh += [("r", h), (n2, h), (n3, h), ("r", F(3, 2))]
            elif flow:
                rh += [("r", h), (n2, h), (n3, h), (name(notes[0] + 12), h), (n3, h), (n2, h)]
            else:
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
    # Intro, "the lights go down": a deep C, a tower bell (ring modulation) tolling twice, the snow motif once,
    # augmented, then the accompanist alone.
    INTRO = "r:12 Cmaj9:3 Fmaj9/C:3 Cmaj9:3 G9sus4:3"
    b = P.block("hn-intro", 8, meter=M, seg=4)
    own(b)
    piano(b, INTRO, sparse={4, 5})
    b.line("bass", "C2:12 C2:12", inst="r07_cbass")
    b.line("bellL", "G3:6 r:6 G3:6 r:6", inst="r07_ringbell")
    b.line("pluckL1", "C5:6 r:6 C5:6 r:6", inst="r07_carrier")
    b.line("bellR", "r:7.5 C6:1.5 G5:1.5 A5:3 r:10.5", human=1)
    b.fcurve("sid5", (0, -100), (8, 0))
    b.dyn(["keysL3", "keysR1"], (4, 6), (8, 8)).dyn("bass", (0, 6), (8, 5)).dyn("bellL", (0, 9), (4, 7))
    b.dyn("bellR", (0, 6))

    # ---------------------------------------------------------------------------------------------------------
    # Verse: the recital. Bars 0-10 are voice and piano alone; the piano's left hand answers "O holy night" in
    # the gap after "birth". From "Long lay the world" a clarinet adds a descant in contrary motion (trio); at
    # "A thrill of hope" the double bass enters, and for the second "for yonder breaks" a horn and soft strings.
    clar = "r:36 " + J(
        "E5:1.5 D5:1 C5:0.5", "C5:3", "E5:1 D5:0.5 E5:1 G5:0.5", "D5:3", "E5:3", "D#5:1.5 F#5:1.5",
        "E5:1.5 D5:1 B4:0.5", "A4:2.5 r:0.5",
        "F5:1.5 E5:1.5", "D5:1.5 F5:1.5", "E5:3", "E5:1 D5:0.5 C5:1.5", "A4:1 D5:0.5 F5:1.5", "E5:1.5 D5:1.5",
        "G5:1.5 E5:1.5", "E5:1 D5:0.5 C5:1.5")
    horn = "r:72 " + J("D4:1.5 C4:1.5", "B3:3", "C4:1 D4:0.5 E4:1.5", "F4:1.5 D4:1.5")
    PADS_V = "r:72 Dm11:3 G13:3 C69/E:3 G13sus4:3"
    b = P.block("verse", 28, meter=M, seg=4)
    own(b)
    piano(b, VERSE_PROG, against=[VERSE, clar, horn], sparse={0, 1, 2, 3, 4},
          lh_over={9: "E3:2.5 E3:0.5", 10: "G3:3"})
    pads(b, PADS_V, lo="D3", hi="D4", against=[VERSE, clar, horn])
    reinst(b, PADS, "r07_pad")
    b.line("lead2", VERSE, human=1)
    b.line("wind", clar, human=1)
    b.line("brass", horn, human=1)
    b.line("bass", "r:57 G1:9 E2:3 A1:3 D2:3 G1:3 E2:3 G1:3", inst="r07_cbass")
    b.fcurve("sid1", (0, -50), (28, 50)).fcurve("sid5", (0, -50), (28, 50)).fcurve("sid8", (24, -200), (28, -50))
    b.dyn("lead2", (0, 7), (4, 9), (8, 7), (11, 8), (17, 10), (19, 8), (24, 10), (28, 9))
    b.dyn(["keysL3", "keysR1"], (0, 7), (11, 8), (19, 9), (28, 10)).dyn("wind", (12, 5), (17, 7), (19, 6), (28, 7))
    b.dyn("brass", (24, 6), (28, 7)).dyn(PADS, (24, 2), (28, 4)).dyn("bass", (19, 6), (28, 8))

    # ---------------------------------------------------------------------------------------------------------
    # First refrain in C, inward: still the singer and the piano (now flowing), the clarinet silent. Strings and
    # the double bass join under "O night divine"; the last cadence is deceptive (G9 -> Am9).
    PADS_R = "r:24 " + " ".join(REF1_PROG.split()[8:])
    b = P.block("refrain", 24, meter=M, seg=4)
    own(b)
    piano(b, REF1_PROG, against=[REFRAIN], flow=True, lo="E3", hi="G4")
    pads(b, PADS_R, lo="E3", hi="E4", against=[REFRAIN])
    reinst(b, PADS, "r07_pad")
    b.line("lead2", REFRAIN, human=1)
    b.line("bass", "r:24 G1:6 C2:3 A1:3 G1:6 C2:3 A1:3 G1:6 C2:3 F1:3 G1:6 A1:6", inst="r07_cbass")
    b.fcurve("sid1", (0, 0), (18, 150), (24, 0)).fcurve("sid5", (0, 0), (18, 150), (24, 0))
    b.fcurve("sid8", (8, -150), (18, 50), (24, -100))
    b.dyn("lead2", (0, 8), (4, 9), (8, 11), (12, 8), (16, 10), (19, 12), (22, 9), (24, 7))
    b.dyn(["keysL3", "keysR1"], (0, 8), (8, 10), (12, 8), (18, 11), (24, 7))
    b.dyn(PADS, (8, 3), (18, 6), (24, 3)).dyn("bass", (8, 6), (18, 9), (24, 6))

    # ---------------------------------------------------------------------------------------------------------
    # Fugato on "Fall on your knees" (subject: third, second, root of a minor chord, then its ninth while the
    # chord turns major). The bed is silent. Entries fall through the circle of fifths: clarinet in A minor,
    # horn in D minor, voice in G minor, double bass in C minor; each voice continues with the countersubject.
    # Then a stretto over a G pedal, the strings return, and G7b9 opens into C minor = vi of E-flat.
    wind = J("C5:2 B4:0.5 A4:0.5", "B4:3", "A4:1 C5:0.5 D5:1 C5:0.5", "C5:1.5 F#4:1 A4:0.5", "D5:3",
             "D5:1.5 B4:1.5", "C5:1.5 Eb5:1.5", "F5:1.5 D5:1.5",
             "Eb5:2 D5:0.5 C5:0.5", "D5:3", "C5:1.5 Eb5:1.5", "B4:1.5 D5:1.5", "F5:1.5 D5:1.5", "D5:1.5 F5:1.5")
    brass = "r:6 " + J("F4:2 E4:0.5 D4:0.5", "E4:3", "D4:1 F4:0.5 G4:1 F4:0.5", "F4:1.5 B3:1 D4:0.5",
                       "Eb4:1.5 C4:1.5", "B3:1.5 D4:1.5",
                       "C4:3", "G4:2 F4:0.5 Eb4:0.5", "F4:3", "F4:1.5 D4:1.5", "D4:1.5 B3:1.5", "B3:1.5 D4:1.5")
    voice = "r:12 " + J("Bb4:2 A4:0.5 G4:0.5", "A4:3", "G4:1 Bb4:0.5 C5:1 Bb4:0.5", "Ab4:1.5 G4:1.5",
                        "G4:3", "r:3", "Bb4:2 Ab4:0.5 G4:0.5", "Ab4:3", "Ab4:1.5 G4:1.5", "G4:3")
    FUG_PADS = "r:24 Cm/G:3 G7:3 Fm9/G:3 G7b9:3 G7b9:3 G7b9:3"
    b = P.block("fugato", 14, meter=M, seg=4)
    own(b)
    pads(b, FUG_PADS, lo="G3", hi="G4", against=[wind, brass, voice])
    reinst(b, PADS, "r07_strings")
    arp_keys(b, "r:36 G7b9:6", n=3, lo="G5", hi="G6", speeds=(2, 3), against=[wind], roles=HALO)
    b.line("wind", wind, human=1)
    b.line("brass", brass, human=1)
    b.line("lead2", voice, human=1)
    b.line("bass", "r:18 Eb2:2 D2:0.5 C2:0.5 D2:3 G1:18", inst="r07_cbass")
    b.fcurve("sid8", (8, -200), (14, 150)).fcurve("sid5", (12, 100), (14, 150)).fcurve("sid1", (12, 100), (14, 150))
    b.dyn("wind", (0, 8), (4, 8), (8, 9), (14, 11)).dyn("brass", (2, 8), (8, 9), (14, 11))
    b.dyn("lead2", (4, 8), (8, 9), (14, 11)).dyn("bass", (6, 10), (8, 9), (14, 12))
    b.dyn(PADS, (8, 3), (14, 9)).dyn(HALO, (12, 6), (14, 9))

    # ---------------------------------------------------------------------------------------------------------
    # "Fall on your knees" in E-flat, the peak of the cycle. The lead sings in octave 5 and takes the optional
    # high note (Bb5) on the last "divine". Horn counter-melody in octave 4, clarinet alto, a string section
    # (sawtooth pads), harp (Adam's piano figure on two guitars), a halo of arpeggios above the melody, the
    # double bass an octave below everything, two string desks left and right holding an inverted pedal. Under
    # the top note the clarinet voice turns into a hard-synced sawtooth whose vowel opens while the note holds.
    knees = transpose(REFRAIN, 3)
    # the last note ends 1.5 beats early so that both echoes of the lead finish inside the block
    lead = bars(knees, 0, 18) + " Bb5:4.5 F5:1 F5:0.5 " + bars(knees, 20, 22) + " Eb5:4.5 r:1.5"
    horn = J("C4:1 Eb4:0.5 G4:1.5", "F4:1.5 Eb4:1.5", "D4:1 F4:0.5 G4:1.5", "G4:1.5 E4:1.5", "Ab4:1.5 G4:1 F4:0.5",
             "Eb4:3", "G3:1 C4:0.5 Eb4:1 G4:0.5", "F4:1.5 G4:1 A4:0.5", "Bb4:1 Ab4:0.5 G4:1.5", "F4:1.5 Ab4:1.5",
             "G4:1.5 F4:1 Eb4:0.5", "C4:3", "Bb3:1 C4:0.5 Eb4:1.5", "Ab4:3", "G4:1 F4:0.5 Eb4:1 C4:0.5", "B3:3",
             "Bb3:1 Eb4:0.5 F4:1 Ab4:0.5", "C5:1.5 B4:1 Bb4:0.5", "G4:1 Ab4:0.5 Bb4:1.5", "C5:1.5 Ab4:1.5",
             "Bb4:1.5 G4:1.5", "Ab4:3", "G4:1.5 F4:1 Eb4:0.5", "Eb4:3")
    sweep = " ".join(f"{n}@r07_sync:0.5" for n in "Eb5 F5 G5 Ab5 Bb5 C6 D6 Eb6 F6".split())
    alto = (J("Bb4:3", "C5:1.5 Bb4:1.5", "Bb4:3", "Bb4:1.5 C5:1.5", "C5:1.5 Eb5:1.5", "Ab4:3", "G4:1.5 Bb4:1.5",
              "C5:3", "Eb5:3", "D5:1.5 C5:1.5", "Bb4:3", "Bb4:3", "r:3", "r:3", "r:3", "r:3",
              "C5:1.5 Eb5:1.5", "D5:3") + " " + sweep + " Eb5:1.5 "
            + J("Bb4:1.5 C5:1.5", "Bb4:3", "Bb4:1.5 C5:1.5", "Bb4:3"))
    b = P.block("knees", 24, meter=M, seg=4)
    own(b)
    arp_keys(b, K_PROG, n=3, lo="G5", hi="G6", speeds=(2, 3), against=[lead], min_beats=3, roles=HALO)
    pads(b, K_PROG, lo="Eb3", hi="Bb4", against=[lead, horn, alto.replace("@r07_sync", "")])
    reinst(b, PADS, "r07_strings")
    piano(b, K_PROG, roles=("pluckL2", "pluckR1"), inst="nylon", lo="Eb3", hi="Ab4", against=[lead, horn],
          flow=True, key="harp")
    b.line("lead", lead, human=1)
    b.line("brass", horn, human=1)
    b.line("wind", alto, human=1)
    b.line("bellL", "r:54 Eb5:4.5 r:13.5", inst="r07_carrier")
    b.line("atmos", "r:48 F5:6 Bb5:4.5 r:13.5", inst="r07_halo")
    b.line("bass", "C2:3 Ab1:3 G1:3 C2:3 F1:3 Eb1:3 C2:3 A1:3 Bb1:6 C2:3 Ab1:3 Bb1:6 G1:3 Ab1:3 Bb1:6 Eb1:6 "
                   "Bb1:6 Eb1:6", inst="r07_cbass")
    b.fcurve("sid1", (0, 150), (16, 150), (20, 300), (24, 150)).fcurve("sid5", (0, 150), (16, 150), (20, 300), (24, 150))
    b.fcurve("sid8", (0, 50), (8, 200), (12, 0), (16, 100), (18, 400), (20, 300), (24, 0))
    b.fcurve("sid6", (0, 50), (18, 200), (24, 0)).fcurve("sid2", (0, 0), (17, 0), (18, 150), (20, 300), (21, 0))
    b.dyn("lead", (0, 12), (8, 13), (12, 11), (16, 13), (18, 15), (20, 14), (22, 13), (24, 11))
    b.dyn("brass", (0, 11), (8, 12), (12, 10), (16, 12), (18, 13), (24, 10))
    b.dyn("wind", (0, 10), (8, 11), (12, 9), (16, 11), (18, 12), (20, 11), (24, 9))
    b.dyn(PADS, (0, 10), (8, 12), (12, 9), (16, 12), (18, 14), (22, 12), (24, 9))
    b.dyn(HALO, (0, 9), (12, 8), (18, 12), (24, 8))
    b.dyn(["pluckL2", "pluckR1"], (0, 8), (12, 7), (18, 10), (24, 7)).dyn("atmos", (16, 8))
    b.dyn("bass", (0, 12), (12, 11), (18, 15), (24, 11))

    # ---------------------------------------------------------------------------------------------------------
    # Coda: "night divine" as a three-voice canon at the bar (vibraphone, voice, horn, each an octave lower),
    # the orchestra dissolving. Then the accompanist alone on Dbmaj7#11 over a Db1 pedal with one bell stroke;
    # the vibraphone's G (the Lydian fourth) stays as the fifth of C13sus4, the pivot into Region 8.
    CODA = "Eb69:3 Eb69:3 Cm9:3 Cm9:3 Abmaj9:3 Abmaj9:3 Fm9:3 r:21"
    vib = J("G5:2.5 F5:0.5", "Eb5:3", "r:3", "Eb5:2.5 D5:0.5", "C5:3", "r:3", "r:3", "Ab5:3", "G5:3", "F5:3",
            "G5:3", "G5:3", "G5:3", "r:3")
    voice = J("r:3", "G4:2.5 F4:0.5", "Eb4:3", "r:3", "Eb4:2.5 D4:0.5", "C4:3") + " r:24"
    horn = J("r:3", "r:3", "G3:2.5 F3:0.5", "Eb3:3", "r:3", "Eb3:2.5 D3:0.5", "C3:3") + " r:21"
    b = P.block("hn-coda", 14, meter=M, seg=4)
    own(b)
    pads(b, CODA, lo="Eb3", hi="Eb4", against=[vib, voice, horn])
    reinst(b, PADS, "r07_pad")
    piano(b, "r:21 " + "Dbmaj7#11:3 " * 4 + "C13sus4:3 " * 3, against=[vib], sparse={12, 13})
    b.line("vib", vib, human=1)
    b.line("lead2", voice, human=1)
    b.line("brass", horn, human=1)
    b.line("bellL", "r:21 Ab3:6 r:6 G3:6 r:3", inst="r07_ringbell")
    b.line("pluckL1", "r:21 Db5:6 r:6 C5:6 r:3", inst="r07_carrier")
    b.line("bass", "Eb1:6 C2:6 Ab1:6 F1:3 Db1:12 C2:9", inst="r07_cbass")
    b.fcurve("sid8", (0, 0), (7, -200)).fcurve("sid5", (7, -50), (14, -150))
    b.dyn("vib", (0, 10), (4, 9), (7, 9), (14, 7)).dyn("lead2", (1, 8), (6, 6)).dyn("brass", (2, 7), (7, 5))
    b.dyn(PADS, (0, 8), (7, 2)).dyn(["keysL3", "keysR1"], (7, 8), (14, 6)).dyn("bellL", (7, 7), (11, 6))
    b.dyn("bass", (0, 10), (7, 8), (14, 6))
