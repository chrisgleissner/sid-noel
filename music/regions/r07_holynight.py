"""Region 7: Holy Night. O Holy Night (Adam, 1847) as an aria that grows into a massed choir over a cathedral
pedal: the one real crescendo of the cycle.

Revision 5 (docs/reviews/timbre-lab.md): the aria's roughness on its low and middle notes was beating between its
vibrato and steady partials in the same register. The harp now plays below the aria (C3-G4), the room fifth sits
two octaves lower, the halo arpeggios sit an octave above the tune, the aria's vibrato is narrower (0.12) and it
has no echoes. C major, then A-flat (a chromatic mediant down, not a lift), then
D-flat, reached because A-flat turns into its dominant over sixteen bars.

Texture: verse 1 is one SID: the aria (centre lead, no echoes since revision 5) over an eighth-note
broken-chord accompaniment that is one arpeggio per bar on a single gate (the 12/8 of the hymn, written in 6/8
bars of three beats), with a filter that closes on every bar. Refrain 1 adds a sixteenth-note arpeggio and a
quiet centre choir; "Fall on your knees" sits on vi-iii with a 4-3 suspension. Verse 2 is a cappella in A-flat:
three choirs (left SIDs 2-3, right SIDs 6-7, centre SID 8) pass the tune between them, answer each other and
enter in canon over an organ pedal. Refrain 2 in D-flat: everything, with 32- and 16-foot pedal ranks. Just
before the top, every voice stops and one plain triangle sings "born" alone; then the whole ensemble returns on
IV -> iv(add6) -> I6/4 over a dominant pedal. Coda: the choirs fade in canon, D-flat -> C7b9 (V of F, Region 8).
See NOTES-r07.md.

Release 1.0.2 (docs/reviews/reference-1.0.2.md, review docs/reviews/reference-1.0.2-review.md) keeps this form
and rebalances it for the new SID layout. Verse 1: the harp answers from SID 8 (right) while the aria sings on SID 4
(left). The refrain choirs are one SID voice each, a one-frame sawtooth chord whose filter swells (SID 7). The halo
moves in sixteenths on the left (rising and falling) and in eighths on the right (falling), two commensurate speeds.
Refrain 2 has six lines: the tune on top, two hand-written counter-melodies from its motifs (a brass on the right
whose pulse opens on every note and glides, a bowed sawtooth on the left with slurs), the choir chord, the halo and
the pedal (16-foot on SID 8, 32-foot on SID 5); everything except the halo stays below the tune. The socket SID 10
(optional) adds an organ mixture arpeggio under the tune."""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, transpose, octave, counter_line, inner_voices, arp_line, bass_line  # noqa: F401
from instruments import inst, pwm, pw_sweep, fenv, vib, strike
from idiom import chord_arp, slur

# ---------------------------------------------------------------------------------------------------------------------
# Material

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

# Refrain 2 counter-melodies, written in C like the tune (transposed with it), from the tune's own motifs, with
# rests: counter A (right, a brass) answers the long notes with the turn of "fall on your knees" (G F# G, E D) and
# the rising fourth; counter B (left, a bowed bass voice) enters at "O hear", moves by step under the tune and
# repeats the D-C sigh of "divine" (bars 17-18). Both stay below the tune; the hole at bars 15-16 is kept.
COUNTER_A = ("r:1.5 C4:1 B3:0.5 E4:3 r:1.5 G4:1 F#4:0.5 G4:3 r:1.5 B3:1 C4:0.5 C4:3 r:1.5 E4:1 D4:0.5 "
             "C4:1.5 F4:1.5 E4:3 G4:3 E4:3 F4:3 E4:1.5 D4:1 C4:0.5 F4:3 r:6 "
             "F4:1.5 A4:1.5 Ab4:1.5 F4:1.5 G4:3 F4:3 E4:1.5 G4:1.5 F4:1.5 D4:1.5 E4:3 Ab3:3")
COUNTER_B = ("r:24 A3:1.5 ( B3:1 C4:0.5 ) D4:1.5 B3:1.5 ( C4:1.5 A3:1.5 ) A3:1.5 G3:1.5 G3:1.5 C4:1.5 "
             "A3:1.5 C4:1.5 r:6 ( D4:1.5 C4:1.5 ) ( D4:1.5 C4:1.5 ) C4:1.5 ( B3:1 A3:0.5 ) B3:1.5 G3:1.5 "
             "C4:1.5 A3:1.5 B3:1.5 G3:1.5 C4:3 C4:3")
HALO_R = 22  # the right halo moves in eighths (22 frames per tone, falling) against the left halo's sixteenths
             # (11, rising and falling): two commensurate speeds in contrary shapes, so they never drift apart
M = "6/8"   # one bar = two dotted-quarter pulses = three beats


def _pos68(t):
    """12/8 pulse position -> beat position. Every pulse lasts 1.5 beats; the source's "q e" (0.75 + 0.25 of a
    pulse) becomes 1 + 0.5 beats, the exact 2:1 of compound time."""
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


VERSE = to68(OHN_VERSE)      # 28 bars = 84 beats (bar 1 is the pickup bar)
REFRAIN = to68(OHN_REFRAIN)  # 24 bars = 72 beats

# Harmony, one chord per 6/8 bar unless split. Verse: a descending line cliche C - B - Bb - A - Ab - G under
# "O holy night, the stars are brightly shining" (I, I/7, I7/b7, IV/3, iv/b3, I6/4), a bVI colour in the rest
# bars, the turn to E minor through B7b9 ("worth"), then a dominant pedal under "A thrill of hope".
VERSE_PROG = ("C:3 C/B:3 C7/Bb:3 F/A:3 Fm/Ab:3 C/G:3 Am7:3 Dm7/G:3 C:3 Abmaj7/C:3 C:3 "
              "Am9:3 Am7/G:3 Fmaj9:3 Am/E:3 Em9:3 Cmaj7:3 B7b9:3 Emadd9:3 Em7:3 "
              "Gadd9:3 G7:3 Am7/G:3 F/G:3 Em7/G:3 G7:3 Fmaj7/G:3 G13sus4:3")
# Refrain: vi - V/vi(sus) - iii ("Fall on your knees", 4-3 in the alto), IV with #11, the plagal IV -> iv(add6)
# -> I6/4 at "O night divine", and a deceptive close (vi) before the last cadence.
REFRAIN_PROG = ("Am7:3 Am7:1.5 Esus4:1.5 Em7:3 Cmaj7:3 G/B:3 Fadd9/A:3 C/G:3 G7sus4:3 "
                "Amadd9:3 G:3 Fmaj9:3 Fmaj7#11:3 C/E:3 Dm7:3 G13sus4:3 G13sus4:3 "
                "F6:3 Fm6:3 C/G:3 G7:3 Am7:3 G7:3 C:3 Fm/C:3")
# Verse 2 in A-flat; its last nine bars stand on an A-flat pedal that becomes the dominant of D-flat.
VERSE2_PROG = (
    "Ab:3 Ab/G:3 Ab7/Gb:3 Db/F:3 Dbm/Fb:3 Ab/Eb:3 Fm7:3 Bbm7/Eb:3 Ab:3 Fbmaj7/Ab:3 Ab:3 "
    "Fm9:3 Fm7/Eb:3 Dbmaj9:3 Fm/C:3 Cm9:3 Abmaj7:3 G7:3 Cmadd9:3 Cm7:3 "
    "Ab6:3 Abadd9:3 Fm7/Ab:3 Ab6:3 Abadd9:3 Fm7/Ab:3 Ab6:3 Ab9:3")
REFRAIN2_PROG = ("Bbm7:3 Bbm7:1.5 Fsus4:1.5 Fm7:3 Dbmaj7:3 Ab/C:3 Gbadd9/Bb:3 Db/Ab:3 Ab7sus4:3 "
                 "Bbmadd9:3 Ab:3 Gbmaj9:3 Gbmaj7#11:3 Db/F:3 Ebm7:3 Ab13sus4:3 Ab13sus4:3 "
                 "Gb6:3 Gbm6:3 Db/Ab:3 Ab7:3 Bbm7:3 Ab7:3 Db:3 Db:3")
INTRO_PROG = "Cmaj7:3 Fmaj9/C:3 Cmaj7:3 Fm6/C:3"
CODA_PROG = "Dbmaj7:3 Bbm9:3 Gbmaj7:3 Gbm6:3 C7sus4:3 C7b9:3"

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # The aria: one sawtooth frame for the consonant, then a breathing pulse; vibrato that waits and grows; short
    # glides between notes, as a singer's portamento.
    "r07_aria": inst("pulse", [2, 7, 11, 8], pulse=pwm(0.36, 0.48, 70, start=0.40),
                     table=[{"wave": "saw", "frames": 1}, {"wave": "pulse"}], vibrato=vib(0.12, 5.0, 24, 30),
                     porta=3),
    # The same singer's voice reduced to a plain triangle: the one unaccompanied phrase before the top.
    "r07_solo": inst("triangle", [4, 6, 13, 9], vibrato=vib(0.14, 4.6, 30, 40), porta=3),
    # The 12/8 accompaniment: one arpeggio per bar on the filtered centre channel; the filter closes over the bar,
    # so each bar is struck bright and dies away, as a harp would.
    "r07_harp": inst("pulse", [0, 10, 9, 9], pw=0.45, filt=fenv("1900Hz", 7, "lowpass", (-5, 110))),
    # Sixteenth-note arpeggios on SIDs 1 (left) and 5 (right), filtered: a halo, never a lead. Since 1.0.2 these
    # SIDs run at volume 15 (they were at 5), so the halo is softer by its filter and envelope instead.
    "r07_halo": inst("triangle", [2, 9, 9, 9], filt=fenv("1700Hz", 2, "lowpass", (-3, 120), (2, 120), loop=1)),
    # Left choir: square-ish pulses whose width breathes (never narrow), a slow swell, a late shallow vibrato.
    "r07_choirL": inst("pulse", [7, 6, 11, 9], pulse=pwm(0.40, 0.58, 90), vibrato=vib(0.12, 4.8, 30, 40),
                       filt=fenv("5000Hz", 0, "lowpass")),
    # Right choir: a thinner, reedier pulse breathing on its own slower cycle across notes.
    "r07_choirR": inst("pulse", [7, 6, 11, 9], pulse=pwm(0.33, 0.47, 120, reset=False), vibrato=vib(0.10, 5.3, 40, 40),
                       filt=fenv("5000Hz", 0, "lowpass")),
    # Centre choir on SID 8: sawtooth through a resonant low-pass that opens a little on every chord (a vowel).
    "r07_choirC": inst("sawtooth", [8, 6, 12, 10], filt=fenv("800Hz", 9, "lowpass", (3, 70), (-1, 150)),
                       vibrato=vib(0.08, 4.6, 40, 60)),
    # The refrains' choir as one SID voice: the chord as a one-frame arpeggio on a sawtooth (the C64's own choir),
    # its resonant low-pass swelling open over each chord and closing again (SID 7, right).
    "r07_choir1": inst("sawtooth", [8, 6, 12, 10], filt=fenv("500Hz", 8, "lowpass", (4, 60), (-2, 120))),
    # Brass for counter A (SID 6, right): a narrow pulse that opens on every note (the blat of a horn), through a
    # warm low-pass, gliding into each note (portamento).
    "r07_horn": inst("pulse", [4, 7, 10, 7], pulse=pw_sweep(0.16, 0.46, 40), filt=fenv("1300Hz", 5, "lowpass"),
                     vibrato=vib(0.10, 5.0, 28, 30), porta=4),
    # Counter B (SID 2, left): a bowed sawtooth, dark low-pass, slurred groups played legato.
    "r07_bow": inst("sawtooth", [6, 6, 11, 8], filt=fenv("650Hz", 3, "lowpass"), vibrato=vib(0.10, 4.8, 30, 36)),
    # Organ pedal ranks: the 32-foot rank a plain triangle an octave below the bass (octave 1, 33-62 Hz), the
    # 16-foot rank a square through a closed low-pass (warm, no buzz).
    "r07_pedal32": inst("triangle", [9, 0, 15, 11], hr=0),
    "r07_pedal16": inst("pulse", [7, 0, 15, 10], pw=0.5, filt=fenv("260Hz", 3, "lowpass")),
    # Timpani: a noise frame, the octave, then the triangle at pitch, phase reset by the test bit.
    "r07_timp": inst("triangle", [1, 9, 0, 9], table=strike("tri", 12, first="noise"), hr=("test", 2)),
    # Optional socket SID 10: an organ mixture, the chord as a one-frame arpeggio on a soft triangle.
    "r07_mixture": inst("triangle", [8, 6, 10, 10]),
    # The room above the quiet side SIDs: a soft open fifth that also sets their filters for the lead's echoes.
    "r07_room": inst("triangle", [11, 0, 12, 11], filt=fenv("2200Hz", 2, "lowpass")),
})

PEDAL32 = "keysR2"   # the 32-foot rank: SID 5 (right), so SID 4 (left) does not carry aria, bass and pedal
CHOIR_L = ("pluckL1", "bellL", "pluckL2", "lead2")
CHOIR_R = ("pluckR1", "bellR", "pluckR2", "vib")
CHOIR_C = ("padL1", "padL2", "padL3")


def _put(b, role, line, ins):
    b.line(role, with_inst(line, ins))


def build():
    # -----------------------------------------------------------------------------------------------------------------
    # Intro, 4 bars: the accompaniment alone, plagal (I - IV/1 - I - iv/1), the room around it.
    b = P.block("hn-intro", 4, meter=M, seg=4)
    b.line("padL1", arp_line(INTRO_PROG, n=3, lo="C3", hi="G4", speed=22, inst="r07_harp", pattern=(-1, 0, 1, 2, 1, 0),
                             key="harp"))
    _put(b, "keysL1", "C3:12", "r07_room")
    _put(b, "keysR1", "G3:12", "r07_room")
    b.dyn("padL1", (0, 6), (4, 9)).dyn(["keysL1", "keysR1"], (0, 3), (4, 4))

    # -----------------------------------------------------------------------------------------------------------------
    # Verse 1, 28 bars: the aria (SID 4, left) alone with its accompaniment, which answers from SID 8 (right) since
    # 1.0.2. The room fifth follows the line cliche.
    b = P.block("hn-verse1", 28, meter=M, seg=4)
    b.line("lead", with_inst(VERSE, "r07_aria"))
    b.line("padL1", arp_line(VERSE_PROG, n=3, lo="C3", hi="G4", speed=22, inst="r07_harp",
                            pattern=(-1, 0, 1, 2, 1, 0), key="harp", avoid=_avoid(VERSE_PROG, [VERSE])))
    _put(b, "keysL1", octave("C5:27 Ab4:3 C5:15 B4:15 G4:24", -2), "r07_room")
    _put(b, "keysR1", octave("G5:27 Eb5:3 G5:15 E5:6 D#5:3 E5:6 D5:24", -2), "r07_room")
    b.dyn("lead", (0, 11), (9, 12), (12, 11), (19, 13), (28, 12)).dyn("padL1", (0, 9), (19, 10), (28, 10))
    b.dyn(["keysL1", "keysR1"], (0, 4), (28, 5))
    b.fcurve("sid8", (0, 0), (9, 60), (12, 0), (19, 120), (28, 200))

    # -----------------------------------------------------------------------------------------------------------------
    # Refrain 1, 24 bars: sixteenth arps join the eighths; a quiet centre choir; the alto's 4-3 at "knees"; a
    # left and then a right counter-voice answer the long notes.
    b = P.block("hn-refrain1", 24, meter=M, seg=4)
    b.line("lead", with_inst(REFRAIN, "r07_aria"))
    b.line("padL1", arp_line(REFRAIN_PROG, n=3, lo="C3", hi="G4", speed=22, inst="r07_harp",
                            pattern=(-1, 0, 1, 2, 1, 0), key="harp", avoid=_avoid(REFRAIN_PROG, [REFRAIN])))
    b.line("keysL1", arp_line(REFRAIN_PROG, n=3, lo="C6", hi="C7", speed=11, inst="r07_halo",
                              shape="updown", key="haloL", avoid=_avoid(REFRAIN_PROG, [REFRAIN])))
    b.line("keysR1", arp_line(REFRAIN_PROG, n=3, lo="C6", hi="C7", speed=HALO_R, inst="r07_halo",
                              shape="down", key="haloR", avoid=_avoid(REFRAIN_PROG, [REFRAIN])))
    # the choir: one SID voice, the chord as a one-frame arpeggio whose filter swells (the 4-3 at "knees" is in the
    # harmony, Esus4 - Em7)
    b.line("pluckR2", chord_arp(REFRAIN_PROG, "C4", "A4", n=3, speed=1, key="choirC", inst="r07_choir1",
                                avoid=_avoid(REFRAIN_PROG, [REFRAIN])))
    inner = inner_voices(REFRAIN_PROG, 3, "C4", "A4", against=[REFRAIN], key="choirC")
    cl = counter_line(REFRAIN_PROG, "E4", "A5", against=[REFRAIN] + inner, rhythm=[[F(3, 2), F(3, 2)]], start="G4")
    _put(b, "pluckL1", place(72, (3, _cut_span(cl, 3, 33))), "r07_choirL")
    _put(b, "pluckR1", place(72, (36, _cut_span(cl, 36, 66))), "r07_choirR")
    b.dyn("lead", (0, 13), (8, 12), (16, 14), (20, 14), (24, 12)).dyn("padL1", (0, 10), (24, 9))
    b.dyn(["keysL1", "keysR1"], (0, 5), (16, 8), (24, 6)).dyn("pluckR2", (0, 5), (16, 8), (24, 6))
    b.dyn(["pluckL1", "pluckR1"], (0, 6), (16, 8), (24, 6))
    b.fcurve("sid7", (0, -100), (16, 150), (24, 0)).fcurve("sid8", (0, 150), (24, 50))

    # -----------------------------------------------------------------------------------------------------------------
    # Verse 2, 28 bars, A-flat, a cappella: three choirs and an organ pedal. Phrase 1 (bars 1-11): the left
    # choir has the tune, the right choir answers in dotted quarters, the centre holds. Phrase 2 (12-19): the
    # tune crosses to the right choir, the left answers. Phrase 3 (20-28, "A thrill of hope"): a canon, left
    # sopranos, right sopranos one bar later, left tenors two bars later an octave below, over an A-flat pedal.
    b = P.block("hn-verse2", 28, meter=M, seg=4)
    tune = octave(transpose(VERSE, -4), 1)
    p1, rest_ = _cut_span(tune, 0, 33), _cut_span(tune, 33, 84)
    p2, p3 = _cut_span(rest_, 0, 24), _cut_span(rest_, 24, 51)
    sop_l = place(84, (0, p1), (57, _canon_src(p3, 3)))
    sop_r = place(84, (33, p2), (60, _canon_src(p3, 6)))
    ten_l = place(84, (63, octave(_canon_src(p3, 9), -1)))
    bass16 = bass_line(VERSE2_PROG, 36)
    lines = [sop_l, sop_r, ten_l, bass16]
    centre = inner_voices(VERSE2_PROG, 3, "Ab3", "F4", against=lines, key="choirC2")
    lines += centre
    ans = counter_line(VERSE2_PROG, "Eb4", "Eb5", against=lines, rhythm=[[F(3, 2), F(3, 2)]], start="Ab4")
    lines.append(ans)
    alt = counter_line(VERSE2_PROG, "C4", "C5", against=lines, rhythm=[[F(3)]], start="Eb4")
    lines.append(alt)
    low = counter_line(VERSE2_PROG, "G3", "G4", against=lines, rhythm=[[F(2), F(1)]], start="C4")
    for role, ln in zip(CHOIR_C, centre):
        _put(b, role, ln, "r07_choirC")
    _put(b, "pluckL1", sop_l, "r07_choirL")
    _put(b, "pluckR1", sop_r, "r07_choirR")
    _put(b, "bellL", place(84, (0, _cut_span(alt, 0, 33)), (36, _cut_span(ans, 36, 57))), "r07_choirL")
    _put(b, "bellR", place(84, (3, _cut_span(ans, 3, 33)), (36, _cut_span(alt, 36, 57))), "r07_choirR")
    _put(b, "pluckL2", place(84, (36, _cut_span(low, 36, 57)), (63, _cut_span(ten_l, 63, 84))), "r07_choirL")
    _put(b, "pluckR2", place(84, (12, _cut_span(low, 12, 33))), "r07_choirR")
    _put(b, PEDAL32, bass_line(VERSE2_PROG, 24), "r07_pedal32")
    _put(b, "bass", bass16, "r07_pedal16")
    b.dyn(["pluckL1", "pluckR1"], (0, 10), (11, 11), (19, 11), (28, 13))
    b.dyn(["bellL", "bellR", "pluckL2", "pluckR2"], (0, 8), (28, 11))
    b.dyn(list(CHOIR_C), (0, 6), (19, 7), (28, 10)).dyn(PEDAL32, (0, 9), (19, 11), (28, 12))
    b.dyn("bass", (0, 7), (28, 10))
    b.fcurve("sid8", (0, -50), (11, 100), (19, 0), (28, 250))

    # -----------------------------------------------------------------------------------------------------------------
    # Refrain 2, 24 bars, D-flat: the full sound with six lines. The tune (left, the top line) over two hand-written
    # counter-melodies (A right, B left, entering at bar 9), the choir as one swelling one-frame chord (right), the
    # halo above (left sixteenths, right eighths), the organ pedal (16-foot left, 32-foot right) and timpani. Bars 15-16
    # ("born"): every voice stops but one triangle. The socket SID 10 (optional) adds an organ mixture below the tune.
    b = P.block("hn-refrain2", 24, meter=M, seg=2)
    mel = _even_repeats(transpose(REFRAIN, 1))
    hole = (42, 48)                                   # bars 15-16, in beats
    b.line("lead", _hole_inst(mel, hole, "r07_aria", "r07_solo"))
    b.line("keysL1", _gap(arp_line(REFRAIN2_PROG, n=3, lo="Db6", hi="Db7", speed=11, inst="r07_halo",
                                   shape="updown", key="haloL", avoid=_avoid(REFRAIN2_PROG, [mel])), hole))
    b.line("keysR1", _gap(arp_line(REFRAIN2_PROG, n=3, lo="Db6", hi="Db7", speed=HALO_R, inst="r07_halo",
                                   shape="down", key="haloR", avoid=_avoid(REFRAIN2_PROG, [mel])), hole))
    b.line("pluckR2", _gap(chord_arp(REFRAIN2_PROG, "Db4", "Bb4", n=3, speed=1, key="choirC3", inst="r07_choir1",
                                     avoid=_avoid(REFRAIN2_PROG, [mel])), hole))
    b.line("brass", _gap(with_inst(transpose(COUNTER_A, 1), "r07_horn"), hole))
    b.line("wind", _gap(slur(transpose(COUNTER_B, 1), "r07_bow"), hole))
    bass16 = bass_line(REFRAIN2_PROG, 37)
    b.line("echo", _gap(arp_line(REFRAIN2_PROG, n=3, lo="Db4", hi="Db5", speed=1, inst="r07_mixture",
                                 key="mixture"), hole))
    _put(b, "padL1", _gap(bass16, hole), "r07_pedal16")      # the 16-foot rank on SID 8 (right), not under the tune
    _put(b, PEDAL32, _gap(bass_line(REFRAIN2_PROG, 25), hole), "r07_pedal32")
    _put(b, "percL", "Db2:3 r:9 Ab1:3 r:21 Db2:1.5 Db2:1.5 r:15 Ab1:1.5 Ab1:1.5 Ab1:3 r:12", "r07_timp")
    b.dyn("lead", (0, 12), (14, 14), (15, 11), (16, 11), (17, 14), (24, 12))
    b.dyn("brass", (0, 11), (14, 12), (17, 13), (24, 11)).dyn("wind", (0, 11), (14, 12), (17, 13), (24, 11))
    b.dyn("pluckR2", (0, 9), (14, 11), (17, 12), (24, 9)).dyn(["keysL1", "keysR1"], (0, 6), (24, 8))
    b.dyn("echo", (0, 4), (17, 7), (24, 5))
    b.dyn("padL1", (0, 8), (17, 11), (24, 9)).dyn(PEDAL32, (0, 11), (17, 14), (24, 12)).dyn("percL", (0, 9), (24, 11))
    b.fcurve("sid7", (0, 0), (14, 250), (17, 350), (24, 100)).fcurve("sid2", (0, 0), (17, 150), (24, 0))
    b.fcurve("sid8", (0, 0), (17, 120), (24, 0))
    b.fcurve("sid6", (0, 0), (17, 200), (24, 0))

    # -----------------------------------------------------------------------------------------------------------------
    # Coda, 6 bars: "O night divine" passes from choir to choir and fades; D-flat turns to C7b9.
    b = P.block("hn-coda", 6, meter=M, seg=2)
    frag = "F5:3 Eb5:1.5 Eb5:1.5 Db5:3"
    _put(b, "pluckL1", place(18, (0, frag)), "r07_choirL")
    _put(b, "pluckR1", place(18, (4.5, octave(frag, -1))), "r07_choirR")
    _put(b, "lead2", place(18, (9, "Bb4:3 G4:3 E4:2")), "r07_choirL")
    c = inner_voices(CODA_PROG, 3, "Db4", "Bb4", against=[place(18, (0, frag)), place(18, (9, "Bb4:3 G4:3 E4:3"))], key="choirC3")
    for role, ln in zip(CHOIR_C, c):
        _put(b, role, ln, "r07_choirC")
    _put(b, "bass", bass_line(CODA_PROG, 37), "r07_pedal16")
    _put(b, PEDAL32, "Db1:12 C1:6", "r07_pedal32")
    b.line("keysL1", arp_line(CODA_PROG, n=3, lo="Db6", hi="Db7", speed=3, inst="r07_halo", key="haloL"))
    b.dyn(["pluckL1", "pluckR1", "lead2"], (0, 10), (6, 6)).dyn(list(CHOIR_C), (0, 9), (6, 5))
    b.dyn("bass", (0, 9), (6, 7)).dyn(PEDAL32, (0, 11), (6, 8)).dyn("keysL1", (0, 6), (6, 4))
    b.fcurve("sid8", (0, 100), (6, -150))


# ---------------------------------------------------------------------------------------------------------------------
# Local helpers

def _tie_repeats(line):
    """Repeated pitches joined into one held note."""
    out = []
    for t in line.split():
        n, d = t.rsplit(":", 1)
        if out and n != "r" and out[-1][0] == n:
            out[-1][1] += F(d)
        else:
            out.append([n, F(d)])
    return " ".join(f"{n}:{d}" for n, d in out)


def _even_repeats(line, short=F(1, 2)):
    """A repeated pitch whose second note lasts `short` beats (half a beat = 22 frames, the first echo's delay:
    the echo drops it) becomes two equal notes."""
    toks = line.split()
    for i in range(1, len(toks)):
        a, da = toks[i - 1].rsplit(":", 1)
        b, db = toks[i].rsplit(":", 1)
        if a == b and a != "r" and F(db) == short and F(da) >= 1:
            half = (F(da) + F(db)) / 2
            toks[i - 1], toks[i] = f"{a}:{half}", f"{b}:{half}"
    return " ".join(toks)


def _avoid(prog, lines):
    return sounding_per_chord(prog, [parse_line(a) for a in lines])


def _cut_span(line, a, e):
    """The part of a line between beats a and e (notes crossing the edges are shortened; a leading partial note
    becomes a rest)."""
    out, pos = [], F(0)
    a, e = F(a), F(e)
    for tok in line.split():
        n, d = tok.rsplit(":", 1)
        s0, s1 = pos, pos + F(d)
        pos = s1
        lo, hi = max(s0, a), min(s1, e)
        if hi <= lo:
            continue
        out.append(f"{'r' if s0 < a else n}:{hi - lo}")
    return " ".join(out)


def _splice(line, at, text):
    """Replace the beats of a line from `at` for the length of `text` with `text`."""
    total = beats_of(line)
    at = F(at)
    head = _cut_span(line, 0, at)
    tail = _cut_span(line, at + beats_of(text), total)
    return " ".join(x for x in (head, text, tail) if x)


def _gap(line, hole):
    """A line with a rest over the beat span `hole`."""
    total = beats_of(line)
    a, e = map(F, hole)
    parts = [_cut_span(line, 0, a), f"r:{e - a}", _cut_span(line, e, total)]
    return " ".join(x for x in parts if x)


def _hole_inst(line, hole, ins, solo):
    a, e = map(F, hole)
    total = beats_of(line)
    return " ".join(x for x in (with_inst(_cut_span(line, 0, a), ins), with_inst(_cut_span(line, a, e), solo),
                                 with_inst(_cut_span(line, e, total), ins)) if x)


def _canon_src(line, delay):
    """The canon voice: the phrase as written (its entry is placed by the caller), shortened by `delay` beats so
    that every entry ends with the block."""
    return _cut_span(line, 0, beats_of(line) - F(delay))
