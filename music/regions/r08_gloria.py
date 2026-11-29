"""Region 8: Gloria. Angels We Have Heard on High with interlocking left/right Gloria melismas, It Came Upon the
Midnight Clear (Willis) in 3/4 (F major). Enters from Region 7's pivot into F, leaves on Eb13 into A-flat."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS, to_abs, from_abs, parse_line, octave, transpose, split_at  # noqa: F401

# Material: public-domain carols in F, quarter note = 1 beat.

# Angels We Have Heard on High (French traditional "Gloria", arr. E. S. Barnes), F major, 4/4.
ANG_VERSE = "A4:1 A4:1 A4:1 C5:1 C5:1.5 Bb4:0.5 A4:2 A4:1 G4:1 A4:1 C5:1 A4:1.5 G4:0.5 F4:2"
ANG_MELISMA = ("C5:2 D5:0.5 C5:0.5 Bb4:0.5 A4:0.5 Bb4:2 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 "
               "A4:2 Bb4:0.5 A4:0.5 G4:0.5 F4:0.5 G4:1.5 C4:0.5 C4:2")
ANG_EXC = "F4:1 G4:1 A4:1 Bb4:1"                    # "in ex-cel-sis"
ANG_REF1 = ANG_MELISMA + " " + ANG_EXC + " A4:2 G4:2"            # first ending, 24 beats
ANG_REF2 = ANG_MELISMA + " " + ANG_EXC + " A4:2 G4:2 F4:4"       # second ending, 28 beats
ANG = " ".join([ANG_VERSE, ANG_VERSE, ANG_REF1, ANG_REF2])       # 84 beats

ANG_PROG = (  # verse, verse reharmonised, refrain (first ending), refrain reharmonised (second ending)
    "Fmaj9:2 Fmaj9/A:2 Dm9:1 C13sus4:1 Fmaj9:2 Fmaj9:2 Dm9:2 Gm9:1 C13sus4:1 F69:2 "
    "Dm9:2 Bbmaj9:2 C13sus4:2 Fmaj9:2 Bbmaj9:2 Am7:2 Gm9:1 C13sus4:1 F69:2 "
    "F69:2 Bb69:2 Gm9:2 C13:2 F69:2 Bb69:2 Gm9:2 C13:2 Dm9:2 Bb69:2 C13sus4:2 C13:2 "
    "Am7:2 Bb69:2 Gm9:2 C13:2 Dm9:2 Bb69:2 Gm9:2 C13:2 Dm7:2 Bb69:2 Gm9/C:2 C13:2 F69:4")
ANG_PROG2 = (  # second statement: new colours in the verses, the refrain as before but warmer at the cadences
    "Bbmaj9:2 Fmaj9/A:2 Gm9:1 C13sus4:1 Fmaj9:2 Dm9:2 Bbmaj9:2 Gm9:1 C13sus4:1 F69:2 "
    "Dm9:2 Bbmaj9#11:2 C13sus4:2 Fmaj9/A:2 Bbmaj9:2 Am7:2 Gm9:1 C13sus4:1 F69:2 "
    "F69:2 Bb69:2 Gm9:2 C13:2 Dm9:2 Bb69:2 Gm9:2 C13:2 Dm9:2 Bb69:2 C13sus4:2 C13:2 "
    "Am7:2 Bb69:2 Gm9:2 C13:2 Dm9:2 Bb69:2 Gm9:2 C13:2 Dm7:2 Bb69:2 Gm9/C:2 C13:2 F69:4")

# It Came Upon the Midnight Clear (R. S. Willis, "Carol", 1850), written in B-flat 6/8 (eighth = 1/2 beat, one
# 6/8 bar = one 3/4 bar here), transposed up a fifth to F. Bar 0 holds the pickup; the tune ends in bar 16.
_MID_BB = ("r:2.5 F4:0.5 "
           "D5:1 A4:0.5 C5:0.5 Bb4:0.5 G4:0.5 F4:1 G4:0.5 F4:1 F4:0.5 G4:0.5 A4:0.5 Bb4:0.5 Bb4:0.5 C5:0.5 D5:0.5 "
           "C5:2.5 F4:0.5 "
           "D5:1 A4:0.5 C5:0.5 Bb4:0.5 G4:0.5 F4:1 G4:0.5 F4:1 F4:0.5 G4:1 G4:0.5 A4:0.5 G4:0.5 F4:0.5 "
           "Bb4:2.5 D5:0.5 "
           "D5:1 D4:0.5 D4:0.5 E4:0.5 F#4:0.5 G4:1 A4:0.5 Bb4:1 D5:0.5 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 A4:0.5 G4:0.5 "
           "F4:2.5 F4:0.5 "
           "D5:1 A4:0.5 C5:0.5 Bb4:0.5 G4:0.5 F4:1 G4:0.5 F4:1 F4:0.5 G4:1 G4:0.5 A4:0.5 G4:0.5 F4:0.5 "
           "Bb4:2.5 r:0.5")
MID = transpose(_MID_BB, 7)  # C5..A5 (51 beats)
MID_PROG = ("C9sus4:3 "
            "Fmaj9:3 Bbmaj9:3 Dm9:1.5 Bbmaj9:1.5 C9sus4:3 "
            "Fmaj9:3 Bbmaj9:3 Gm9:1.5 C9sus4:1.5 F69:3 "
            "A9:3 Dm9:3 G9:3 C9sus4:3 "
            "Fmaj9:3 Bbmaj9:3 Gm9:1.5 C9sus4:1.5 F69:3")
MID_PROG2 = ("Gm9/C:3 "
             "Dm9:3 Bbmaj9:3 Gm9:1.5 Bbmaj9/C:1.5 C9sus4:3 "
             "Fmaj9/A:3 Bbmaj9#11:3 Gm9:1.5 C13:1.5 F69:3 "
             "A13sus4:1.5 A9:1.5 Bbmaj9#11:3 G9:3 Gm9/C:3 "
             "Dm9:3 Bbmaj9:3 Gm9:1.5 C9sus4:1.5 F69:3")

INTRO_PROG = "Fmaj9:4 Bbmaj9#11/F:4 Fmaj9:4 Bb69:4 Gm9:4 C13sus4:4"
INTER_PROG = "Dm7:4 Bbmaj9#11:4 Gm7:4 Bbmaj9/C:4 C13sus4:4"
OUTRO_PROG = "Fmaj9:4 Dm9:4 Bbmaj9:4 Dbmaj9:4 Eb13sus4:4 Eb13:4"   # bVI of F = IV of A-flat, then V of A-flat
TAG_PROG = "Dm9:2 Bb69:2 C13sus4:2 C13:2"

# Flute with a softer breath chiff an octave (not two) above the note, so the flute can play in octave 5.
INSTRUMENTS["r08_flute"] = {
    "waveform": "triangle", "adsr": [3, 6, 14, 7],
    "wavetable": [{"wave": "noise", "note": "+12", "frames": 1}, {"wave": "tri", "note": "+0"}],
    "vibrato": {"depth": 0.16, "rate": 5.2, "delay": 16, "fade": 30},
    "filtertable": [{"cutoff": "6000Hz", "resonance": 0, "type": "lowpass"}],
}

SNOW = "G6:0.5 D6:0.5 E6:3"        # snow motif (Eb6 Bb5 C6 in D-flat) in F
SNOW_AB = "Bb5:0.5 F5:0.5 G5:3"    # the same in A-flat, for the pivot
# Alto of the Barnes refrain (first ending), a real counter-melody in octave 4.
ANG_ALTO = "F4:1 A4:0.5 G4:0.5 F4:3 G4:0.5 F4:0.5 E4:3 F4:0.5 E4:0.5 D4:2 C4:1.5 C4:0.5 C4:2 C4:1 D4:1 F4:1 G4:1 F4:2 E4:2"
JB_HEAD = "A5:1 A5:1 A5:2"         # "jingle bells" head motif in F


def interlock(line, roles=("bellL", "bellR"), k=0):
    """Split a melody note by note between a left and a right voice; each note rings until that voice's next note,
    so the two SIDs weave one line between the speakers."""
    notes, total = to_abs(parse_line(octave(line, k) if k else line))
    out = []
    for side in (0, 1):
        mine = [n for i, n in enumerate(notes) if i % 2 == side]
        rung = []
        for j, (s, d, t) in enumerate(mine):
            end = mine[j + 1][0] if j + 1 < len(mine) else total
            for s2, d2, t2 in notes:
                if s < s2 < end and abs(midi(t2) - midi(t)) % 12 in (1, 11):
                    end = s2
                    break
            rung.append((s, end - s, t))
        out.append(from_abs(rung, total))
    return out


SCALE_F = [0, 2, 4, 5, 7, 9, 11]


def sixth_below(line, tonic=5):
    """Diatonic sixth below every note (parallel sixths, the classic second voice of the Gloria)."""
    out = []
    for tok in line.split():
        n, d = tok.split(":")
        if n in ("r", "~"):
            out.append(tok); continue
        m = midi(n)
        deg = SCALE_F.index((m - tonic) % 12)
        steps = 5  # down a sixth = down five scale steps
        k = deg - steps
        target = tonic + SCALE_F[k % 7] + 12 * (k // 7) + 12 * ((m - tonic - SCALE_F[deg]) // 12)
        out.append(f"{name(target)}:{d}")
    return " ".join(out)


def guide(prog, lo, hi, against):
    """guide_line without major sevenths and thirteenths (they rub against roots and ninths in the pads)."""
    items = progression(prog)
    mel = to_abs(parse_line(against))[0]
    prev, t, out = midi(lo) + 5, F(0), []
    for sym, beats in items:
        root, ivs, _ = parse_chord(sym)
        pcs = [(root + i) % 12 for i in ivs if i % 12 in (3, 4, 10, 5)] or [(root + ivs[1]) % 12]
        ms = [midi(n) for s, d, n in mel if s < t + beats and s + d > t]
        cands = [n for n in range(midi(lo), midi(hi) + 1) if n % 12 in pcs
                 and not any(abs(n - m) % 12 in (0, 1, 11) for m in ms)]
        if not cands:  # any chord tone that does not rub against the melody
            allpcs = [(root + i) % 12 for i in ivs]
            cands = [n for n in range(midi(lo), midi(hi) + 1) if n % 12 in allpcs
                     and not any(abs(n - m) % 12 in (1, 11) for m in ms)]
        if not cands:
            out.append(("r", beats)); t += beats; continue
        n = min(cands, key=lambda c: (abs(c - prev), c))
        out.append((name(n), beats)); prev = n; t += beats
    return out


def canon(line, delay, k=0):
    """The line delayed by `delay` beats (and k octaves), clipped to the original length."""
    notes, total = to_abs(parse_line(octave(line, k) if k else line))
    return from_abs([(s + delay, d, t) for s, d, t in notes if s + delay < total], total)


class _Capture:
    """Stand-in block that records the lines a kit helper writes, so they can be delayed (kit helpers that use
    voice_progression on every chord do not accept rests)."""
    def __init__(self):
        self.lines = {}

    def line(self, role, ev, **kw):
        self.lines[role] = parse_line(ev) if isinstance(ev, str) else list(ev)


def later(b, rest_beats, helper, prog, *args, **kw):
    """Run a kit helper (arp_pair, ostinato) on prog and place its lines after rest_beats of rest."""
    cap = _Capture()
    helper(cap, prog, *args, **kw)
    for role, ev in cap.lines.items():
        b.line(role, [("r", F(rest_beats))] + ev)


def pslice(prog, lo, hi=None):
    """The chords of a progression between beat lo and hi (chord boundaries), as a progression string."""
    out, pos = [], F(0)
    for tok in prog.split():
        d = F(tok.split(":")[1])
        if pos >= lo and (hi is None or pos + d <= hi):
            out.append(tok)
        pos += d
    return " ".join(out)


def build():
    global b
    # Intro: F-major shimmer out of Region 7's pivot; the snow motif, then the Gloria melisma far away on vibes.
    b = P.block("r08-intro", 6)
    arp_keys(b, INTRO_PROG, speeds=(3, 4))
    b.fcurve("sid1", (0, -250), (6, 0)).fcurve("sid5", (0, -200), (4, 150), (6, 50)).fcurve("sid8", (0, -250), (6, 50))
    pads(b, "r:4 " + " ".join(INTRO_PROG.split()[1:]))
    b.line("bellL", "r:1 " + SNOW + " r:4 " + SNOW + " r:11", human=1)
    b.line("bellR", "r:5 " + SNOW + " r:15", human=1)
    b.line("vib", "r:12 C6:2 D6:0.5 C6:0.5 Bb5:0.5 A5:0.5 Bb5:2 C6:0.5 Bb5:0.5 A5:0.5 G5:0.5 A5:4", human=1)
    b.line("bass", two_feel("r:8 Fmaj9:4 Bbmaj9:4 Gm9:4 C13sus4:4", approach=0))
    b.dyn(KEYS, (0, 5), (6, 8)).dyn(PADS, (1, 2), (6, 6)).dyn("vib", (3, 6), (5, 8), (6, 6)).dyn("bass", (2, 7), (6, 9))
    b.dyn(["bellL", "bellR"], (0, 8), (6, 6))

    # Angels, first statement: verse on the voice, "and the mountains" on the flute, the refrain on the lead with a
    # guide-tone counter-melody; the repeated refrain becomes interlocking bells over plucked guitars, with the
    # vibraphone answering the melisma in canon two beats behind.
    b = P.block("r08-angels", 21)
    v1, v2 = ANG_VERSE, ANG_VERSE
    arp_keys(b, ANG_PROG, against=[ANG], speeds=(2, 3))
    b.fcurve("sid1", (0, -100), (8, 100), (14, 200), (21, 0))
    b.fcurve("sid5", (0, -50), (8, 150), (14, 300), (21, 50)).fcurve("sid8", (0, -150), (14, 250), (21, 0))
    pads(b, ANG_PROG, against=[ANG])
    b.line("wind", "r:16 " + octave(v2, 1) + " r:52", inst="r08_flute", human=1)
    b.line("lead", "r:32 " + ANG_REF1 + " " + ANG_REF2, human=1)
    b.line("brass", "r:32 " + ANG_ALTO + " r:28", human=1)
    bl, br = interlock(ANG_MELISMA, k=1)
    b.line("bellL", [("r", F(56))] + bl + [("r", F(12))], human=1)
    b.line("bellR", [("r", F(56))] + br + [("r", F(12))], human=1)
    b.line("lead2", v1 + " r:68", human=1)
    b.line("vib", parse_line("r:12 " + JB_HEAD + " r:40 " + sixth_below(ANG_MELISMA) + " r:12"), human=1)
    later(b, 56, arp_pair, pslice(ANG_PROG, 56))
    b.line("bass", two_feel(ANG_PROG))
    b.line("percL", "r:56 " + "r:1 w:1 r:1 w:1 " * 7)
    b.dyn("lead2", (0, 8), (2, 10), (4, 8), (14, 7), (18, 9), (21, 6)).dyn("wind", (4, 8), (6, 10), (8, 8))
    b.dyn("lead", (8, 10), (10, 12), (14, 10), (18, 12), (21, 9)).dyn("brass", (8, 5), (12, 7), (14, 5))
    b.dyn(["bellL", "bellR"], (14, 8), (17, 10), (21, 7)).dyn(["pluckL2", "pluckR1"], (14, 5), (18, 8), (21, 6))
    b.dyn(KEYS, (0, 6), (8, 8), (14, 9), (21, 7)).dyn(PADS, (0, 3), (4, 5), (14, 8), (21, 6))
    b.dyn("bass", (0, 8), (8, 10), (21, 10)).dyn("percL", (14, 2), (18, 4), (21, 2)).dyn("vib", (3, 7), (4, 6), (14, 6), (18, 8), (21, 6))

    # It Came Upon the Midnight Clear in 3/4: clarinet over interlocking guitars and a slow high shimmer.
    b = P.block("r08-midnight", 17, meter="3/4", seg=4)
    arp_pair(b, MID_PROG)
    arp_keys(b, MID_PROG, lo="Db4", hi="Bb5", n=3, speeds=(4, 3), against=[MID])
    b.fcurve("sid1", (0, -150), (12, 150), (17, -50)).fcurve("sid5", (0, -100), (12, 250), (17, 0))
    b.fcurve("sid8", (0, -100), (12, 200), (17, 0))
    pads(b, MID_PROG, lo="Ab3", hi="Ab4", against=[MID])
    b.line("wind", MID, human=1)
    b.line("lead2", guide(MID_PROG, "F3", "D4", against=MID), human=1)
    b.line("bass", two_feel(MID_PROG, meter=3))
    b.line("bellR", "r:12 " + octave("G5:0.5 F5:0.5 E5:2", 0) + " r:36", human=1)
    b.line("vib", "r:24 " + "A5:1 A5:1 A5:1" + " r:24", human=1)
    b.dyn("wind", (0, 9), (4, 11), (8, 9), (12, 12), (17, 8)).dyn("lead2", (0, 4), (12, 7), (17, 4))
    b.dyn(["pluckL2", "pluckR1"], (0, 8), (12, 9), (17, 6)).dyn(["keysL1", "keysR1"], (0, 5), (12, 7), (17, 5))
    b.dyn(PADS, (0, 4), (12, 8), (17, 5)).dyn("vib", (8, 6), (9, 5))

    # Interlude: the Gloria sequence handed between the bell SIDs (left/right), thin texture, snow motif.
    b = P.block("r08-interlude", 5)
    seq = "C6:2 D6:0.5 C6:0.5 Bb5:0.5 A5:0.5 Bb5:2 C6:0.5 Bb5:0.5 A5:0.5 G5:0.5 A5:2 Bb5:0.5 A5:0.5 G5:0.5 F5:0.5 G5:4"
    bl, br = interlock(seq + " r:4")
    b.line("bellL", bl, human=1)
    b.line("bellR", br, human=1)
    sparkle(b, INTER_PROG, against=[seq + " r:4"])
    b.fcurve("sid1", (0, 0), (5, -150)).fcurve("sid5", (0, 200), (5, -100)).fcurve("sid8", (0, 100), (5, -100))
    pads(b, INTER_PROG, against=[seq + " r:4"])
    b.line("vib", sixth_below(seq + " r:4"), human=1)
    b.line("lead2", "r:16 " + "r:2.5 C5:0.5 A5:1", human=1)  # the Midnight Clear pickup, as a call
    b.line("bass", [("D2", F(4)), ("Bb1", F(4)), ("G1", F(4)), ("C2", F(8))])
    b.line("percR", "r:4 " + "z:0.5 r:0.5 " * 12 + "r:4", human=1)
    b.dyn(["bellL", "bellR"], (0, 9), (4, 7)).dyn("vib", (0, 6), (4, 8), (5, 5)).dyn(["keysL3", "keysR3"], (0, 5), (5, 3))
    b.dyn(PADS, (0, 6), (5, 3)).dyn("bass", (0, 8), (5, 6)).dyn("percR", (1, 2), (3, 4), (5, 1)).dyn("lead2", (4, 7))

    # Midnight Clear again, reharmonised, the melody passed voice -> vibes -> brass -> lead, a guide-tone line on
    # the clarinet, cross-rhythm ostinato and the sparkle layer.
    b = P.block("r08-midnight2", 17, meter="3/4", seg=4)
    m_a, m_rest = split_at(MID, 15)
    m_b, m_rest = split_at(m_rest, 12)
    m_c, m_d = split_at(m_rest, 12)
    arp_keys(b, MID_PROG2, lo="Ab3", hi="Eb5", speeds=(2, 3), against=[MID])
    sparkle(b, MID_PROG2, against=[MID])
    ostinato(b, MID_PROG2)
    b.fcurve("sid1", (0, 50), (12, 250), (17, 0)).fcurve("sid5", (0, 100), (12, 300), (17, 50))
    b.fcurve("sid8", (0, 0), (12, 300), (17, 0))
    pads(b, MID_PROG2, against=[MID])
    b.line("lead2", m_a + " r:36", human=1)
    b.line("vib", "r:15 " + m_b + " r:24", human=1)
    b.line("brass", "r:27 " + octave(m_c, -1) + " r:12", human=1)
    b.line("lead", "r:39 " + m_d, human=1)
    b.line("wind", guide(MID_PROG2, "Bb3", "G4", against=MID), human=1)
    b.line("bass", two_feel(MID_PROG2, meter=3))
    b.line("percR", "r:3 " + "z:0.5 r:0.5 z:0.5 z:0.5 r:1 " * 15 + "r:3", human=1)
    b.dyn("lead2", (0, 9), (4, 11), (5, 9)).dyn("vib", (5, 9), (8, 10), (9, 8)).dyn("brass", (9, 10), (11, 12), (13, 10))
    b.dyn("lead", (13, 10), (15, 12), (17, 9)).dyn("wind", (0, 5), (12, 7), (17, 5))
    b.dyn(KEYS, (0, 7), (12, 9), (17, 7)).dyn(["pluckL1", "pluckR2"], (0, 5), (12, 8), (17, 6))
    b.dyn(["keysL3", "keysR3"], (0, 4), (12, 6), (17, 4)).dyn(PADS, (0, 5), (12, 9), (17, 6))
    b.dyn("percR", (0, 2), (12, 4), (17, 2)).dyn("bass", (0, 9), (17, 10))

    # Angels, second statement and climax: verse on the brass, "and the mountains" on voice and flute in octaves,
    # then both refrains with the lead and the interlocking bells and guitars; vibes in canon; soft brushes.
    b = P.block("r08-angels2", 23)
    ang2 = ANG + " " + ANG_EXC + " A4:2 G4:2"      # tag: "in excelsis Deo" once more, to the half cadence
    prog2 = ANG_PROG2 + " " + TAG_PROG
    arp_keys(b, prog2, against=[ang2], speeds=(2, 3))
    sparkle(b, "r:32 " + pslice(prog2, 32), against=[ang2])
    b.fcurve("sid1", (0, 0), (8, 200), (18, 300), (23, 0))
    b.fcurve("sid5", (0, 50), (8, 250), (18, 350), (23, 0)).fcurve("sid8", (0, 0), (18, 300), (23, -50))
    pads(b, prog2, against=[ang2])
    b.line("brass", ANG_VERSE + " r:76", human=1)
    b.line("lead2", "r:16 " + ANG_VERSE + " r:52 " + ANG_EXC + " A4:2 G4:2", human=1)
    b.line("wind", "r:16 " + octave(ANG_VERSE, 1) + " r:24 " + octave(ANG_REF2, 1) + " r:8", inst="r08_flute", human=1)
    b.line("lead", "r:32 " + ANG_REF1 + " " + ANG_REF2 + " r:8", human=1)
    bl1, br1 = interlock(ANG_MELISMA, k=1)
    bl2, br2 = interlock(ANG_MELISMA, k=1)
    b.line("bellL", [("r", F(32))] + bl1 + [("r", F(8))] + bl2 + [("r", F(20))], human=1)
    b.line("bellR", [("r", F(32))] + br1 + [("r", F(8))] + br2 + [("r", F(20))], human=1)
    b.line("vib", parse_line("r:32 " + sixth_below(ANG_MELISMA) + " r:8 " + sixth_below(ANG_MELISMA))
           + parse_line("r:12 " + octave(ANG_EXC + " A4:2 G4:2", 1)), human=1)
    later(b, 56, ostinato, pslice(prog2, 56))
    arp_pair(b, prog2)
    b.line("bass", two_feel(prog2))
    b.line("percL", "r:32 " + "r:1 w:1 r:1 w:1 " * 15)
    b.line("percR", "r:56 " + "z:0.5 z:0.5 r:0.5 z:0.5 " * 14 + "r:8", human=1)
    b.dyn("brass", (0, 9), (2, 11), (4, 9)).dyn("lead2", (4, 8), (6, 10), (8, 7), (21, 8), (23, 6))
    b.dyn("wind", (4, 7), (8, 6), (14, 7), (18, 9), (21, 6)).dyn("lead", (8, 11), (12, 12), (14, 11), (18, 13), (21, 10))
    b.dyn(["bellL", "bellR"], (8, 8), (12, 10), (14, 8), (18, 10), (21, 8)).dyn("vib", (8, 6), (18, 8), (21, 9), (23, 6))
    b.dyn(["pluckL2", "pluckR1"], (0, 6), (14, 8), (21, 7), (23, 5)).dyn(["pluckL1", "pluckR2"], (14, 5), (18, 8), (21, 5))
    b.dyn(KEYS, (0, 7), (14, 9), (21, 9), (23, 7)).dyn(["keysL3", "keysR3"], (8, 4), (18, 6), (23, 4))
    b.dyn(PADS, (0, 5), (14, 8), (21, 9), (23, 6)).dyn("bass", (0, 9), (14, 10), (23, 9))
    b.dyn("percL", (8, 2), (18, 4), (23, 2)).dyn("percR", (14, 2), (18, 4), (21, 2))

    # Outro: settle in F, the snow motif, then D-flat major (bVI of F, IV of A-flat) and Eb13 into Region 9.
    b = P.block("r08-outro", 6)
    arp_keys(b, OUTRO_PROG, speeds=(3, 4))
    b.fcurve("sid1", (0, -50), (6, -250)).fcurve("sid5", (0, 0), (6, -200)).fcurve("sid8", (0, 0), (6, -250))
    pads(b, OUTRO_PROG)
    b.line("bellL", "r:1 " + SNOW + " r:19", human=1)
    b.line("bellR", "r:12 " + SNOW_AB + " r:8", human=1)
    b.line("vib", "r:4 A5:2 Bb5:0.5 A5:0.5 G5:0.5 F5:0.5 F5:4 r:12", human=1)
    b.line("bass", [("F2", F(4)), ("D2", F(4)), ("Bb1", F(4)), ("Db2", F(4)), ("Eb2", F(8))])
    b.dyn(KEYS, (0, 7), (6, 5)).dyn(PADS, (0, 6), (4, 5), (6, 3)).dyn("bass", (0, 8), (6, 6)).dyn("vib", (1, 7), (3, 5))
    b.dyn(["bellL", "bellR"], (0, 8), (6, 7))
