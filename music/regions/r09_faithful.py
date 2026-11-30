"""Region 9: Faithful (A-flat). O Come, All Ye Faithful (4/4), orchestral, and Away in a Manger (Kirkpatrick, 3/4)
as chamber music. Enters from Region 8's Eb13, ends quietly on Ab13sus4 into Region 10's Silent Night in D-flat.

Form: tolling bells and a horn call - the Adeste verse for flute, horn, cello and two string choirs (left, right),
stopping on the dominant - Away in a Manger as a duo (vibraphone, one guitar, plucked bass) - again as a canon of
voice and flute with celesta and strings - a four-part fugato on the Adeste head - "O come let us adore him" as a
terrace that ends in a four-part chorale with all ten SIDs - outro and pivot. See NOTES-r09.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS, st, to_abs, from_abs, parse_line, octave, transpose, split_at  # noqa: F401
from kit import bass_of  # noqa: F401

from r08_gloria import interlock, later, pslice, fresh, pads_i, ring, resplit, _Capture  # noqa: F401  (also defines r08_flute)

# Material: public-domain carols in A-flat, quarter note = 1 beat.

# O Come, All Ye Faithful (Adeste Fideles, J. F. Wade), from G up a semitone. Bar 0 holds the pickup.
ADESTE = ("r:3 Ab4:1 "
          "Ab4:2 Eb4:1 Ab4:1 Bb4:2 Eb4:2 C5:1 Bb4:1 C5:1 Db5:1 C5:2 Bb4:1 Ab4:1 "      # O come all ye faithful
          "Ab4:2 G4:1 F4:1 G4:1 Ab4:1 Bb4:1 C5:1 G4:2 F4:1.5 Eb4:0.5 Eb4:4 "             # joyful and triumphant
          "Eb5:2 Db5:1 C5:1 Db5:2 C5:2 Bb4:1 C5:1 Ab4:1 Bb4:1 G4:2 Eb4:1 Ab4:1 "         # come and behold him
          "Ab4:1 G4:1 Ab4:1 Bb4:1 Ab4:2 Eb4:1 C5:1 C5:1 Bb4:1 C5:1 Db5:1 C5:2 Bb4:1 C5:1 "  # O come let us adore him x2
          "Db5:1 C5:1 Bb4:1 Ab4:1 G4:2 Ab4:1 Db5:1 C5:2 Bb4:1.5 Ab4:0.5 Ab4:4")         # O come let us adore him, Christ the Lord
A_VERSE, _rest = split_at(ADESTE, 36)       # bars 0-8: up to "triumphant"
A_BEHOLD, A_REFRAIN = split_at(_rest, 16)   # bars 9-12: "come and behold him"; then the refrain (32 beats)
A_REF1, A_REF2 = split_at(A_REFRAIN, 16)    # two "adore him" lines; the third with "Christ the Lord"
A_REF3 = " ".join(A_REF2.split()[:-1])      # the third line without its final long note (12 beats)

# The verse as it is set here: the tune an octave up (flute), a counter-melody for the horn, a cello bass, and
# functional harmony with secondary dominants (C7/E to F minor, B-flat 7 to E-flat, twice).
VERSE_TUNE = octave(A_VERSE + " " + " ".join(A_BEHOLD.split()[:-2]), 1) + " r:2"      # 52 beats, ends on the dominant
VERSE_HORN = ("r:4 C4:1 Db4:0.5 Eb4:0.5 C4:1 Eb4:1 G4:1 F4:1 Eb4:1 Db4:1 C4:1 Eb4:1 Eb4:1 F4:1 Eb4:1 C4:1 Db4:1 C4:1 "
              "C4:1 Bb3:0.5 Ab3:0.5 Bb3:1 Ab3:1 Eb4:1 C4:1 Bb3:1 Ab3:1 Eb4:2 D4:1.5 Eb4:0.5 G4:1 F4:0.5 Eb4:0.5 Db4:2 "
              "C4:2 Bb3:1 Ab3:1 F4:1 Eb4:0.5 Db4:0.5 Eb4:1 Ab4:1 Eb4:1 Eb4:1 F4:1 F4:1 Eb4:2 Db4:2")
VERSE_BASS = ("Ab2:4 Ab2:4 Eb2:4 Ab2:1 Bb2:1 Ab2:1 Db3:1 Ab2:2 Eb2:1 Ab2:1 "
              "F2:2 E2:1 F2:1 Bb2:1 Ab2:1 G2:1 F2:1 Bb2:4 Eb2:2 G2:2 "
              "Ab2:2 G2:1 Ab2:1 Bb2:2 C3:2 Ab2:2 F2:1 D2:1 Eb2:4")
VERSE_PROG = ("Abadd9:4 Abadd9:4 Eb9:4 Abadd9:3 Db69:1 Abadd9:2 Eb7:1 Abadd9:1 "
              "Fm7:2 C7:1 Fm7:1 r:4 Eb69:2 Bb7:2 Ebadd9:2 Eb7:2 "
              "Abadd9:2 Eb7:1 Abadd9:1 Bbm7:2 Abadd9:2 Abadd9:2 Fm7:1 Bb7:1 Ebadd9:2 Eb7:2")
VERSE_SIDES = "LLRBBBBB" "LLL-RRBB" "LLLRRBBBBB"    # which string choir plays each chord: Left, Right, Both

# Away in a Manger (W. J. Kirkpatrick, "Cradle Song", 1895), from F up a minor third, 3/4. Bar 0 holds the pickup;
# the last note is held for the whole final bar.
MANGER = ("r:2 Eb4:1 "
          "Ab4:1 Ab4:1 Bb4:0.5 C5:0.5 Ab4:1 Ab4:1 C5:0.5 Db5:0.5 Eb5:1 Eb5:1 F5:1 Db5:2 Bb4:0.5 C5:0.5 "
          "Db5:1 Db5:1 Eb5:1 C5:1 C5:1 Ab4:0.5 C5:0.5 Bb4:1 F4:1 Ab4:1 G4:2 Eb4:1 "
          "Ab4:1 Ab4:1 Bb4:0.5 C5:0.5 Ab4:1 Ab4:1 C5:0.5 Db5:0.5 Eb5:1 Eb5:1 F5:1 Db5:2 Bb4:0.5 C5:0.5 "
          "Db5:1 Db5:1 Eb5:1 C5:1 C5:1 Ab4:0.5 C5:0.5 Bb4:1 F4:1 G4:1 Ab4:3")
M_PHRASE = "Eb4:1 Ab4:1 Ab4:1 Bb4:0.5 C5:0.5 Ab4:1 Ab4:1 C5:0.5 Db5:0.5 Eb5:1 Eb5:1 F5:1 Db5:2 Bb4:0.5 C5:0.5"  # 13 beats
M_LAST = "Db5:1 Db5:1 Eb5:1 C5:1 C5:1 Ab4:0.5 C5:0.5 Bb4:1 F4:1 G4:1 Ab4:3"     # "the little Lord Jesus asleep on the hay"
# First verse: plain chamber harmony, with one secondary dominant (B-flat 7) and a 4-2 chord (Eb7/Db to Ab/C).
MANGER_DUO = ("Abadd9:3 Bbm7:3 Eb7:3 "
              "Abadd9:3 Abadd9:3 Abadd9/C:3 Db69:3 Eb7/Db:3 Abadd9/C:3 Bb7:3 Eb7:3 "
              "Abadd9:3 Fm7:3 Abadd9/Eb:3 Db69:3 Eb7/Db:3 Abadd9/C:3 Bbm7:2 Eb7:1 Abadd9:3")       # 2 bars of vamp + 17
# Second verse: modal mixture (G-flat, the flat seventh degree), a deceptive ending, then a 4-bar codetta.
MANGER_PROG2 = ("Bbm9/Eb:3 "
                "Fm9:3 Dbmaj9:3 Bbm9:1.5 Eb9sus4:1.5 Gbmaj9#11:3 Db69/F:3 Fm9:3 Bbm9:1.5 Eb9sus4:1.5 Eb13:3 "
                "Dbmaj9/Ab:3 Dbmaj9:3 Gbmaj9#11:3 Eb13sus4:3 Gbmaj9:3 Fm9:3 Bbm9:1.5 Eb13:1.5 Fm9:3 "
                "Db69:3 Abadd9/C:3 Bbm7:2 Eb7:1 Abadd9:3")                                           # 17 + 4 bars

# Fugato on the Adeste head (subject: "O come, all ye faithful"; tonal answer on the dominant; the countersubject
# rises through a tetrachord like "joyful and triumphant"). Entries: cello, horn, reed, lead; then a stretto of
# lead and cello two beats apart. 10 bars.
FUGA_BASS = ("Ab2:2 Eb2:1 Ab2:1 Bb2:2 Eb2:2 "
             "C3:1 Db3:0.5 Eb3:0.5 F3:1 Eb3:0.5 Db3:0.5 Db3:1 C3:0.5 Bb2:0.5 G2:1 Ab2:0.5 Bb2:0.5 "
             "Ab2:2 C3:2 G2:2 Eb2:2 Ab2:2 F2:2 Db2:2 Eb2:2 r:2 Ab2:2 Eb2:1 Ab2:1 Bb2:2")
FUGA_TENOR = ("r:8 Eb4:2 Ab3:1 Eb4:1 F4:2 Bb3:2 "
              "C4:1 Db4:0.5 Eb4:0.5 C4:1 Eb4:0.5 C4:0.5 Bb3:1.5 G3:0.5 G3:1 Ab3:0.5 Bb3:0.5 "
              "C4:2 Ab3:2 Ab3:2 Eb4:2 Eb4:2 Eb4:1 F4:1 G4:1 Ab4:1 F4:2")
FUGA_ALTO = ("r:16 Ab4:2 Eb4:1 Ab4:1 Bb4:2 Eb4:2 "
             "C5:1 Db5:0.5 Eb5:0.5 F5:1 Eb5:0.5 Db5:0.5 Db5:1 C5:0.5 Bb4:0.5 G4:1 Ab4:0.5 Bb4:0.5 "
             "C5:1 Bb4:1 C5:1 Db5:1 C5:2 Bb4:2")
FUGA_SOP = "r:24 Eb6:2 Ab5:1 Eb6:1 F6:2 Bb5:2 Ab5:2 Eb5:1 Ab5:1 Bb5:2 Eb5:2"

# "O come let us adore him" as a terrace (13 bars with the pickup bar): reed and cello; reed, horn and strings; a
# four-part chorale (lead, reed, horn, cello) that ends deceptively on F minor; the last line again with everyone,
# through a minor subdominant (Dbm/Fb) and a 4-3 suspension over the dominant.
CH_TUNE = "r:2 Eb4:1 Ab4:1 " + A_REF1 + " " + A_REF3 + " Ab4:2 Bb4:1 C5:1 " + A_REF3 + " Ab4:4"        # 52 beats
CH_SOP = "r:20 " + octave(A_REF3 + " Ab4:2 Bb4:1 C5:1 " + A_REF3 + " Ab4:4", 1)
CH_ALTO = ("Ab4:1 Ab4:1 F4:1 Eb4:1 Eb4:2 C4:1 F4:1 Eb4:2 Db4:2 C4:2 Eb4:1 Eb4:1 "
           "F4:1 Eb4:1 Db4:1 Eb4:1 Eb4:2 Db4:1 Db4:1 Eb4:2 Db4:2 C4:4")                                  # from beat 20
CH_TENOR = ("Ab3:1 Bb3:1 Ab3:1 F3:1 Ab3:2 Eb4:1 Eb4:1 "                                                 # from beat 12
            "Db4:1 Eb4:1 Db4:1 Ab3:1 Bb3:2 Ab3:1 F3:1 Ab3:2 G3:1.5 Ab3:0.5 Ab3:2 G3:1 Ab3:1 "
            "Ab3:1 Ab3:1 F3:1 C4:1 C4:2 Ab3:1 Ab3:1 Ab3:3 G3:0.5 Ab3:0.5 Ab3:4")
CH_BASS = ("Eb2:4 Ab2:1 Eb2:1 Ab2:1 Eb2:1 Ab2:2 C3:2 Ab2:3 Db3:1 Ab2:2 G2:1 Ab2:1 "
           "F2:1 Ab2:1 Bb2:1 C3:1 Eb3:2 F3:1 Bb2:1 Eb3:2 Eb2:2 F2:2 Eb2:1 Ab2:1 "
           "Db3:1 Ab2:1 Bb2:1 C3:1 C3:2 F2:1 E2:1 Eb2:4 Ab2:4")
CH_DESCANT = "r:36 Ab6:4 Eb6:2 Ab6:2 Eb6:8"     # SID 10 only: a descant that exists with the socket SIDs

TOLL_PROG = "r:8 Eb9sus4:8 Eb7:8"
OUTRO_PROG = "Ab69:4 Db69/Ab:4 Bbm9:4 Eb13:4 Abmaj9:4 Dbmaj9:4 Gbmaj9/Ab:4 Ab13sus4:4"   # Ab13sus4 = V of D-flat

# Region-local instruments.
# Cello: a sawtooth through the bass SID's low-pass, bowed (it carries the fugue subject and the chorale bass).
INSTRUMENTS["r09_cello"] = {
    "waveform": "sawtooth", "adsr": [3, 8, 11, 7],
    "vibrato": {"depth": 0.08, "rate": 5, "delay": 24, "fade": 30},
    "filtertable": [{"cutoff": "800Hz", "resonance": 3, "type": "lowpass"}],
}
# Pizzicato bass with a hard restart, for the duo.
INSTRUMENTS["r09_pizz"] = {
    "waveform": "triangle", "adsr": [0, 7, 2, 5], "pulse_width": 0.45, "hard_restart": {"frames": 2, "test": True},
    "wavetable": [{"wave": "pulse", "frames": 1}, {"wave": "tri"}],
    "filtertable": [{"cutoff": "1600Hz", "resonance": 2, "type": "lowpass"}],
}
# Church bell: a triangle ring-modulated by its neighbour voice a major tenth above (inharmonic partials).
INSTRUMENTS["r09_toll"] = {"waveform": "triangle", "ring": True, "adsr": [0, 11, 2, 11]}
# Celesta: the first three frames alternate between the octave and the note, then a triangle rings on.
INSTRUMENTS["r09_celesta"] = {
    "waveform": "triangle", "adsr": [0, 9, 2, 9],
    "wavetable": [{"note": "+12", "frames": 1}, {"note": "+0", "frames": 1}, {"note": "+12", "frames": 1}, {"note": "+0"}],
}
INSTRUMENTS["r09_deep"] = {
    "waveform": "triangle", "adsr": [5, 0, 15, 10], "legato": True, "hard_restart": {"frames": 2, "test": True},
    "filtertable": [{"cutoff": "1200Hz", "resonance": 2, "type": "lowpass"}],
}


def choirs(b, prog, sides, lo="C4", hi="Eb5", inst="strings", key="choirs"):
    """Two string choirs: SID 1 on the left (keysL1, keysL3) and SID 5 on the right (keysR1, keysR3). Each chord
    of prog goes to the left choir (L), the right choir (R), both (B) or neither (-); a rest in prog is silent."""
    v = voice_progression(progression(prog), 4, midi(lo), midi(hi), start=st.get(key))
    st[key] = [x for x in v if x[2] is not None][-1][2]
    lines = {r: [] for r in ("keysL1", "keysR1", "keysL3", "keysR3")}
    for (sym, beats, notes), side in zip(v, sides):
        for k, r in enumerate(lines):
            mine = notes is not None and side in ("B", "LR"[k % 2])
            lines[r].append((name(notes[k]), beats) if mine else ("r", beats))
    for r, ev in lines.items():
        b.line(r, ev, inst=inst)


def waltz(b, prog, role, lo, hi, order=(0, 1, 2), on=(0, 1, 2), inst=None, key="waltz"):
    """A hand-played 3/4 accompaniment for one voice: on each beat the chord tone order[beat] of a three-note
    voicing (low note on 1, upper tones on 2 and 3); beats not in `on` rest."""
    items = progression(prog)
    v = voice_progression(items, 3, midi(lo), midi(hi), start=st.get(key))
    st[key] = [x for x in v if x[2] is not None][-1][2]
    ev, pos, total = [], F(0), sum(d for _, d in items)
    spans, t = [], F(0)
    for sym, beats, notes in v:
        spans.append((t, t + beats, notes)); t += beats
    while pos < total:
        notes = next(n for a, e, n in spans if a <= pos < e)
        k = int(pos) % 3
        ev.append((name(notes[order[k]]), F(1)) if notes is not None and k in on else ("r", F(1)))
        pos += 1
    b.line(role, ev, inst=inst)


def downbeats(prog, lo=32):
    """A plucked bass: the chord's bass note on the first beat of every 3/4 bar."""
    spans, t = [], F(0)
    for sym, beats in progression(prog):
        spans.append((t, t + beats, sym)); t += beats
    out = []
    for bar in range(int(t // 3)):
        sym = next(s for a, e, s in spans if a <= bar * 3 < e)
        out += [(name(bass_of(sym, lo)), F(1)), ("r", F(2))]
    return out


def windows(line, spans):
    """Only the parts of a line inside the given (start, end) beat spans; the rest is silent."""
    notes, total = to_abs(parse_line(line))
    out = []
    for a, e in spans:
        out += [(max(s, F(a)), min(s + d, F(e)) - max(s, F(a)), t) for s, d, t in notes if s < e and s + d > a]
    return from_abs(out, total)


def build():
    global b
    fresh()
    CE, FL = "r09_cello", "r08_flute"

    # Tolling bells (ring modulation, left and right) over the dominant that Region 8 left; a distant horn calls
    # the fugue answer; the two string choirs swell in one after the other.
    b = P.block("r09-toll", 6)
    tl, tr = "Eb4:6 r:6 Eb4:6 r:6", "r:6 Bb3:6 r:6 Bb3:6"
    ring(b, "bellL", tl, "r09_toll", semis=16)
    ring(b, "bellR", tr, "r09_toll", semis=16)
    b.line("bass", resplit("r:2 Eb2:22", 8), inst="r09_deep")
    b.line("brass", "r:12 Eb4:2 Bb3:1 Eb4:1 F4:2 Bb3:2 r:4", human=1)
    choirs(b, TOLL_PROG, "-LR")
    b.fcurve("sid1", (2, -100), (6, 100)).fcurve("sid5", (2, -150), (6, 100))
    b.dyn(["bellL", "bellR"], (0, 12), (6, 9)).dyn("bass", (0, 6), (6, 8)).dyn("brass", (3, 6), (5, 8), (6, 6))
    b.dyn(KEYS, (2, 3), (6, 7))

    # O come, all ye faithful: the tune on the flute in octave 5-6, a horn counter-melody, a cello bass, and two
    # string choirs that answer each other left and right. It stops on the dominant ("come and behold him").
    b = P.block("r09-adeste", 13)
    b.line("wind", VERSE_TUNE, inst=FL, human=1)
    b.line("brass", VERSE_HORN, human=1)
    b.line("bass", VERSE_BASS, inst=CE)
    choirs(b, VERSE_PROG, VERSE_SIDES)
    pads_i(b, "r:28 " + pslice(VERSE_PROG, 28), inst="strings", lo="Ab3", hi="Ab4", against=[VERSE_TUNE, VERSE_HORN])
    b.fcurve("sid1", (0, 0), (4, 150), (8, 100), (13, 0)).fcurve("sid5", (0, 0), (4, 100), (8, 200), (13, 0))
    b.fcurve("sid8", (7, -100), (9, 100), (13, -100))
    b.dyn("wind", (0, 8), (2, 10), (4, 9), (6, 10), (8, 9), (10, 11), (13, 8)).dyn("brass", (1, 6), (5, 8), (8, 7), (11, 8), (13, 6))
    b.dyn("bass", (0, 7), (5, 8), (8, 9), (13, 7)).dyn(KEYS, (0, 5), (4, 7), (8, 8), (11, 8), (13, 5))
    b.dyn(PADS, (7, 3), (9, 6), (12, 6), (13, 3))

    # Away in a Manger, a true duo: vibraphone and one nylon guitar (low note on 1, chord tones on 2 and 3), with
    # a plucked bass note on each downbeat. Two bars of guitar alone come first.
    b = P.block("r09-manger", 19, meter="3/4", seg=4)
    b.line("vib", "r:6 " + MANGER, human=1)
    waltz(b, MANGER_DUO, "pluckL2", "C3", "C4")
    b.line("bass", downbeats(MANGER_DUO), inst="r09_pizz")
    b.dyn("bass", (0, 6), (19, 6))

    # Away in a Manger again: the voice sings it, the flute follows one bar later an octave higher in the first
    # and third phrases (a canon), a celesta (left, right) and soft strings join the guitar. The verse ends
    # deceptively on F minor; the flute alone repeats the last line as a codetta.
    b = P.block("r09-manger2", 21, meter="3/4", seg=4)
    b.line("lead2", MANGER + " r:12", human=1)
    b.line("wind", "r:5 " + octave(M_PHRASE, 1) + " r:11 " + octave(M_PHRASE, 1) + " r:9 " + octave(M_LAST, 1), inst=FL, human=1)
    waltz(b, MANGER_PROG2, "pluckL2", "C3", "C4", key="waltz")
    waltz(b, "r:15 " + pslice(MANGER_PROG2, 15), "bellL", "Ab5", "Ab6", on=(1,), inst="r09_celesta", key="cel")
    waltz(b, "r:15 " + pslice(MANGER_PROG2, 15), "bellR", "Ab5", "Ab6", on=(2,), inst="r09_celesta", key="cel2")
    pads_i(b, "r:27 " + pslice(MANGER_PROG2, 27), inst="strings", lo="Ab3", hi="Ab4", against=[MANGER + " r:12"])
    b.fcurve("sid8", (9, -150), (15, 50), (21, -100))
    b.line("bass", downbeats(MANGER_PROG2), inst="r09_pizz")
    b.dyn("lead2", (0, 8), (4, 10), (8, 9), (12, 10), (17, 7)).dyn("wind", (1, 6), (5, 7), (9, 7), (13, 8), (17, 9), (21, 7))
    b.dyn(["bellL", "bellR"], (5, 8), (13, 12), (21, 8)).dyn(PADS, (9, 2), (15, 5), (21, 3)).dyn("bass", (0, 6), (21, 6))

    # Fugato on "O come, all ye faithful". Four real parts and nothing else: cello, horn, reed, lead.
    b = P.block("r09-fugato", 10)
    b.line("bass", FUGA_BASS, inst=CE)
    b.line("brass", FUGA_TENOR)
    b.line("wind", FUGA_ALTO)
    b.line("lead", FUGA_SOP)
    b.dyn("bass", (0, 10), (2, 8), (8, 8), (10, 10)).dyn("brass", (2, 9), (4, 7), (10, 8))
    b.dyn("wind", (4, 9), (6, 7), (10, 8)).dyn("lead", (6, 8), (8, 9), (10, 8))

    # O come let us adore him: a terrace. Reed over the cello; then the horn and the strings join; then the
    # chorale in four parts with the lead on top; then the last line once more with all ten SIDs: the strings of
    # SID 8 (widened by SID 9) double the choir, the two string choirs answer each other in half bars an octave
    # above the inner parts, harp figures left and right, and a descant on SID 10.
    b = P.block("r09-adore", 13)
    tune12, _ = split_at(CH_TUNE, 20)
    b.line("wind", tune12 + " " + CH_ALTO, human=1)
    b.line("brass", "r:12 " + CH_TENOR, human=1)
    b.line("lead", CH_SOP, human=1)
    b.line("bass", CH_BASS, inst=CE)
    cap = _Capture()
    pads_i(cap, "r:12 Abadd9:3 Db69:1 Abadd9:2 Ebadd9:1 Abadd9:1 r:16", inst="strings", lo="Ab3", hi="Ab4",
           against=[tune12 + " r:16"])
    ten, alt = split_at("r:12 " + CH_TENOR, 36)[1], split_at("r:20 " + CH_ALTO, 36)[1]
    last = [ten, alt, A_REF3 + " Ab4:4"]
    for role, tail in zip(PADS, last):
        b.line(role, cap.lines[role] + parse_line(tail), inst="strings")
    left, right = [(36, 38), (40, 42), (44, 46), (48, 52)], [(38, 40), (42, 44), (46, 48), (48, 52)]
    for role, part, spans in (("keysL1", ten, left), ("keysL3", alt, left), ("keysR1", ten, right), ("keysR3", alt, right)):
        b.line(role, windows("r:36 " + octave(part, 1), spans), inst="strings")
    later(b, 36, arp_pair, "Db69:1 Abadd9:1 Bbm7:1 Abadd9/C:1 Cm7:2 Db69:1 Dbm6:1 Abadd9/Eb:2 Eb9sus4:2 Abadd9:4",
          roles=("pluckL2", "pluckR2"), lo="Ab2", hi="Eb4")
    b.line("spare", CH_DESCANT, inst=FL)
    b.fcurve("sid1", (9, 100), (13, 200)).fcurve("sid5", (9, 150), (13, 200)).fcurve("sid8", (3, -100), (9, 100), (12, 250), (13, 100))
    b.dyn("wind", (0, 8), (3, 9), (5, 8), (9, 9), (13, 8)).dyn("brass", (3, 7), (5, 8), (9, 9), (13, 8))
    b.dyn("lead", (5, 9), (8, 9), (9, 10), (12, 11), (13, 9)).dyn("bass", (0, 7), (5, 9), (9, 10), (13, 9))
    b.dyn(PADS, (3, 3), (5, 5), (9, 7), (12, 8), (13, 6)).dyn(KEYS, (9, 6), (12, 8), (13, 6))
    b.dyn(["pluckL2", "pluckR2"], (9, 8)).dyn("spare", (9, 5), (12, 6), (13, 4))

    # Outro: quiet. The horn says the fugue subject once more at half speed over the returning shimmer; then
    # Gbmaj9/Ab and Ab13sus4, the dominant of D-flat, so Silent Night follows. No music box here.
    b = P.block("r09-outro", 8)
    arp_keys(b, OUTRO_PROG[:-1] + "3.75 r:0.25", speeds=(3, 4))   # released just before Region 10 starts
    b.fcurve("sid1", (0, -100), (8, -300)).fcurve("sid5", (0, -50), (8, -250)).fcurve("sid8", (0, -50), (8, -300))
    pads(b, "r:1 Ab69:3 " + " ".join(OUTRO_PROG.split()[1:]))   # a gap, so the legato pad does not inherit the strings
    b.line("brass", "Ab3:4 Eb3:2 Ab3:2 Bb3:4 Eb3:4 r:16", human=1)
    b.line("bass", "r:1 Ab1:7 Bb1:4 Eb2:4 Ab1:4 Db2:4 Ab1:8", inst="r09_deep")
    b.dyn(KEYS, (0, 6), (8, 4)).dyn(PADS, (0, 5), (8, 2)).dyn("bass", (0, 7), (8, 5)).dyn("brass", (0, 7), (4, 5))
