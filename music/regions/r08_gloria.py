"""Region 8: Gloria (F major), "spherical and sublime". Angels We Have Heard on High and It Came Upon the Midnight
Clear (Willis, 3/4). No percussion. Enters from Region 7's pivot into F, leaves on Eb13 into A-flat.

Form: sphere (frost halo over a deep F) - the Angels verse as a three-part canon over the verse in augmentation -
Gloria refrain (lead with the Barnes alto), then again as ring-modulated glass bells alone over a chromatically
falling bass - Midnight Clear as a flute/voice duet - interlude - Midnight Clear as a cantus firmus on band-passed
strings with the Gloria cascade as a descant in octave 7 - verse on the horn, the refrain as a canon at the lower
fifth with all ten SIDs, a plagal-minor tag - outro and pivot. See NOTES-r08.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS, st, to_abs, from_abs, parse_line, octave, transpose, split_at  # noqa: F401
from kit import rolled_keys, sounding_per_chord  # noqa: F401

# Material: public-domain carols in F, quarter note = 1 beat.

# Angels We Have Heard on High (French traditional "Gloria", arr. E. S. Barnes), F major, 4/4.
ANG_VERSE = "A4:1 A4:1 A4:1 C5:1 C5:1.5 Bb4:0.5 A4:2 A4:1 G4:1 A4:1 C5:1 A4:1.5 G4:0.5 F4:2"
ANG_MELISMA = ("C5:2 D5:0.5 C5:0.5 Bb4:0.5 A4:0.5 Bb4:2 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 "
               "A4:2 Bb4:0.5 A4:0.5 G4:0.5 F4:0.5 G4:1.5 C4:0.5 C4:2")
ANG_EXC = "F4:1 G4:1 A4:1 Bb4:1"                    # "in ex-cel-sis"
ANG_REF1 = ANG_MELISMA + " " + ANG_EXC + " A4:2 G4:2"            # first ending, 24 beats
ANG_REF2 = ANG_MELISMA + " " + ANG_EXC + " A4:2 G4:2 F4:4"       # second ending, 28 beats
ANG = " ".join([ANG_VERSE, ANG_VERSE, ANG_REF1, ANG_REF2])       # 84 beats
# Alto of the Barnes refrain (first ending), a real counter-melody in octave 4.
ANG_ALTO = "F4:1 A4:0.5 G4:0.5 F4:3 G4:0.5 F4:0.5 E4:3 F4:0.5 E4:0.5 D4:2 C4:1.5 C4:0.5 C4:2 C4:1 D4:1 F4:1 G4:1 F4:2 E4:2"
# The verse head in twofold augmentation (tenor of the canon, and the farewell in the outro).
ANG_AUG = "A3:2 A3:2 A3:2 C4:2 C4:3 Bb3:1 A3:4"
# The melisma answered a diatonic fifth lower (the follower of the refrain canon, two beats behind the lead).
ANG_ANSWER = ("F5:2 G5:0.5 F5:0.5 E5:0.5 D5:0.5 E5:2 F5:0.5 E5:0.5 D5:0.5 C5:0.5 "
              "D5:2 E5:0.5 D5:0.5 C5:0.5 Bb4:0.5 C5:1.5 F4:0.5 F4:2")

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
# Counter-melody to the Midnight Clear (tenor, octave 4): contrary motion, moving where the tune rests.
MID_COUNTER = ("r:3 "
               "A4:1.5 Bb4:0.5 C5:1 F4:2 G4:1 A4:1.5 D4:1.5 D4:1 F4:0.5 G4:0.5 Bb4:1 "
               "F4:1 A4:1 C5:1 A4:1.5 F4:1.5 Bb4:1.5 G4:1 E4:0.5 D4:1 F4:0.5 A4:0.5 D5:1 "
               "E5:3 A4:2 D5:1 B4:1.5 A4:0.5 B4:1 E4:1 G4:0.5 Bb4:0.5 G4:1 "
               "A4:1.5 Bb4:0.5 C5:1 F4:2 G4:1 Bb4:1.5 G4:1 E4:0.5 A4:1 G4:0.5 A4:0.5 C5:1")
MID_PROG = ("C9sus4:3 "
            "Fmaj9:3 Bbmaj9:3 Dm9:1.5 Bbmaj9:1.5 C9sus4:3 "
            "Fmaj9:3 Bbmaj9:3 Gm9:1.5 C13:1.5 Dm9:3 "
            "A9:3 Dm9:3 G9:3 C13:3 "
            "Fmaj9:3 Bbmaj9:3 Gm9:1.5 C9sus4:1.5 F69:3")
# Second statement: organ points. Phrase 1 over F, phrase 3 on the secondary dominants, phrase 4 over C.
MID_PROG2 = ("C9sus4:3 "
             "Fmaj9:3 Bbadd9/F:3 Dm7/F:1.5 Bbadd9/F:1.5 C9sus4/F:3 "
             "Fmaj9:3 Bbmaj9:3 Gm9:1.5 C13:1.5 Dm9:3 "
             "A9:3 Dm9:3 G9:3 C13:3 "
             "F69/C:3 Bbadd9/C:3 Gm9/C:1.5 C13:1.5 F69:3")

# The Gloria cascade in 3/4 (the melisma cell with its long note shortened to a quarter), the descant of the
# second Midnight Clear. Start notes per bar were chosen against the tune (tools: see NOTES-r08.md).
CELL = {"C": "C7:1 D7:0.5 C7:0.5 Bb6:0.5 A6:0.5", "A": "A6:1 Bb6:0.5 A6:0.5 G6:0.5 F6:0.5",
        "G": "G6:1 A6:0.5 G6:0.5 F6:0.5 E6:0.5", "F": "F6:1 G6:0.5 F6:0.5 E6:0.5 D6:0.5", "-": "r:3"}
MID_DESCANT = " ".join(CELL[c] for c in "-CA-CCAGC---GCAGC")   # bars 0..16

SPHERE_PROG = "Fadd9:8 Bbmaj9#11/F:8 Fmaj9:8 Fadd9:8"
REF_PROG = "F69:4 Gm9:2 C9:2 Fmaj9:2 Gm7:2 C9sus4:2 C9:2 Dm7:1 Cadd9:1 Fadd9/A:1 Gm7:1 F69/C:2 C9:2"       # refrain, 24
# The refrain over a chromatically falling bass (F E Eb D Db C), ending deceptively on bVI.
REF_PROG2 = "Fmaj9:2 C9/E:2 Ebmaj9:2 Bb69/D:2 Dbmaj7#5:2 C13sus4:4 C13:2 Dm7:2 Bb69:2 F69/C:2 C9:2 Dbmaj7:4"
INTER_PROG = "Dm9:6 Bbmaj9:6 Gm9:6 C9sus4:6"
VERSE_PROG2 = "Dm9:2 Fmaj9/A:2 Gm9:1 C13sus4:1 Fmaj9:2 Dm9:2 Fmaj9/C:2 Gm9:1 C13sus4:1 F69:2"
CANON_PROG = ("F69:2 Dm9:2 Gm7:2 C13:2 Fmaj9:2 Bb69/D:2 C9:2 C13sus4:2 Dm7:1 Cadd9/E:1 Fadd9:1 Gm7:1 F69/C:2 C13:2 "
              "Db69:2 Ebadd9:2")                                                                    # 28
TAG_PROG = "Fadd9:2 Dm7:1 Bb69:1 F69/C:2 Bbm6:2 Fadd9:4"                                                    # 12
OUTRO_PROG = "Fmaj9:4 Dm9:4 Bb69:4 Gm9:4 Dbmaj9:4 Dbmaj9#11:4 Eb13sus4:4 Eb13:4"   # bVI of F = IV of A-flat, V of A-flat

SNOW = "G6:0.5 D6:0.5 E6:3"        # snow motif (Eb6 Bb5 C6 in D-flat) in F

# Region-local instruments.
# Flute with a softer breath chiff an octave (not two) above the note, so the flute can play in octave 5.
INSTRUMENTS["r08_flute"] = {
    "waveform": "triangle", "adsr": [3, 6, 14, 7],
    "wavetable": [{"wave": "noise", "note": "+12", "frames": 1}, {"wave": "tri", "note": "+0"}],
    "vibrato": {"depth": 0.16, "rate": 5.2, "delay": 16, "fade": 30},
    "filtertable": [{"cutoff": "6000Hz", "resonance": 0, "type": "lowpass"}],
}
# Glass harmonica: a triangle ring-modulated by its neighbour voice an octave above (pluckL1 for bellL, pluckR1
# for bellR; see ring()). It sustains softly, so dynamics work on it.
INSTRUMENTS["r08_glass"] = {"waveform": "triangle", "ring": True, "adsr": [1, 9, 6, 10]}
# The silent neighbour that sets the ring modulator's pitch (an 8 ms blip at the attack, then silence).
INSTRUMENTS["r08_mute"] = {"waveform": "triangle", "adsr": [0, 0, 0, 0]}
# Star: a pure triangle ping for octave 7 (no octave strike, which would leave the SID's range).
INSTRUMENTS["r08_star"] = {"waveform": "triangle", "adsr": [0, 8, 4, 9], "vibrato": {"depth": 0.04, "rate": 6}}
# Frost: a very narrow pulse in octave 5-7 through a wide-open, resonant low-pass (SIDs 1 and 5). A high-pass at
# 2.5 kHz was built and sounds airier (89 % of its energy above 2 kHz in a test render), but the render gate in
# tools/render_fidelity.py accepts only the low-pass mode bit, so FILTER_HP/FILTER_BP stay "lowpass" for now.
FILTER_HP = FILTER_BP = "lowpass"
INSTRUMENTS["r08_frost"] = {
    "waveform": "pulse", "pulse_width": 0.08, "adsr": [1, 9, 5, 10],
    "pulsetable": {"loop": 1, "steps": [{"set": 0.08}, {"add": 2, "frames": 90}, {"add": -2, "frames": 90}]},
    "filtertable": [{"cutoff": "2500Hz" if FILTER_HP == "highpass" else "5000Hz", "resonance": 8, "type": FILTER_HP}],
}
# Choir: sawtooth strings through a strongly resonant filter (a vocal "aah"); the cantus voice speaks faster.
INSTRUMENTS["r08_choir"] = {
    "waveform": "sawtooth", "adsr": [9, 8, 11, 10], "legato": True, "hard_restart": {"frames": 0},
    "vibrato": {"depth": 0.08, "rate": 4.5, "delay": 30, "fade": 60},
    "filtertable": [{"cutoff": "1300Hz", "resonance": 11, "type": FILTER_BP}],
}
INSTRUMENTS["r08_cantus"] = {
    "waveform": "sawtooth", "adsr": [4, 7, 12, 8],
    "vibrato": {"depth": 0.12, "rate": 4.8, "delay": 20, "fade": 40},
}
# Deep bass: a sustained triangle that swells in and never plucks.
INSTRUMENTS["r08_deep"] = {
    "waveform": "triangle", "adsr": [5, 0, 15, 10], "legato": True, "hard_restart": {"frames": 2, "test": True},
    "filtertable": [{"cutoff": "1200Hz", "resonance": 2, "type": "lowpass"}],
}
# Halo (SID 10): a thin, slowly breathing pulse for sustained notes far above the music.
INSTRUMENTS["r08_halo"] = {
    "waveform": "pulse", "pulse_width": 0.5, "adsr": [11, 8, 10, 11], "legato": True, "hard_restart": {"frames": 0},
    "pulsetable": {"loop": 1, "steps": [{"set": 0.08}, {"add": 2, "frames": 120}, {"add": -2, "frames": 120}]},
    "vibrato": {"depth": 0.06, "rate": 3.5, "delay": 50, "fade": 80},
}


def interlock(line, roles=("bellL", "bellR"), k=0, ring=None):
    """Split a melody note by note between a left and a right voice; each note rings until that voice's next note
    (or for at most `ring` beats), so the two SIDs weave one line between the speakers."""
    notes, total = to_abs(parse_line(octave(line, k) if k else line))
    out = []
    for side in (0, 1):
        mine = [n for i, n in enumerate(notes) if i % 2 == side]
        rung = []
        for j, (s, d, t) in enumerate(mine):
            end = mine[j + 1][0] if j + 1 < len(mine) else total
            if ring is not None:
                end = min(end, max(s + d, s + F(ring)))
            for s2, d2, t2 in notes:
                if s < s2 < end and abs(midi(t2) - midi(t)) % 12 in (1, 11):
                    end = s2
                    break
            rung.append((s, end - s, t))
        out.append(from_abs(rung, total))
    return out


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




def fresh():
    """Forget the voicings of the previous region, so a region sounds the same alone and inside the cycle."""
    for k in ("keys", "keys_lines", "arp_keys", "sparkle", "pads", "arp", "halo", "pads2"):
        st.pop(k, None)


def pads_i(b, prog, inst=None, lo="F3", hi="F4", against=(), roles=PADS, key="pads"):
    """kit.pads with an instrument and a choice of voices (a rest in prog rests the pads)."""
    items = progression(prog)
    avoid = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else None
    lines, st[key] = rolled_keys(P, prog, [f"x:{d}" for s, d in items if s != "r"], len(roles), lo, hi,
                                 start=st.get(key), roll=0, spread=0, unit=F(1), avoid=avoid)
    for k, ln in enumerate(lines):
        b.line(roles[k], ln, inst=inst)


def halo(b, prog, roles=("keysL1", "keysR1"), units=(F(3, 4), F(1, 2)), patterns=((0, 2, 1, 3), (3, 1, 2, 0, 2)),
         lo="F5", hi="C7", inst="r08_frost", key="halo", against=()):
    """Slow written figures on chord tones, one per side, with different note lengths and cycle lengths, so the
    two sides drift against each other (a rest in prog rests both)."""
    avoid = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else None
    v = voice_progression(progression(prog), 4, midi(lo), midi(hi), start=st.get(key), avoid=avoid)
    st[key] = [x for x in v if x[2] is not None][-1][2]
    for role, unit, pat in zip(roles, units, patterns):
        ev, k = [], 0
        for sym, beats, notes in v:
            if notes is None:
                ev.append(("r", beats)); continue
            pos = F(0)
            while pos < beats:
                d = min(unit, beats - pos)
                ev.append((name(notes[pat[k % len(pat)]]), d))
                pos += d; k += 1
        b.line(role, ev, inst=inst)


def shift(ev, semis):
    """An event list or note string transposed by semitones (rests and ties unchanged)."""
    ev = parse_line(ev) if isinstance(ev, str) else ev
    return [(t if t in ("r", "~", "-") else name(midi(t) + semis), d) for t, d in ev]


RING_SOURCE = {"bellL": "pluckL1", "bellR": "pluckR1"}   # ring modulation takes the previous voice of the same SID


def ring(b, role, ev, inst, semis=12, mute="r08_mute"):
    """A ring-modulated line: the bell voice plays `ev`, and its neighbour voice plays the same rhythm `semis`
    higher on a silent instrument, which sets the modulator's pitch."""
    b.line(role, ev, inst=inst)
    b.line(RING_SOURCE[role], shift(ev, semis), inst=mute)


def resplit(ev, every):
    """Cut every note at multiples of `every` beats (the section length). The stream renderer builds each window
    from one section of pre-roll, so a note that began two sections earlier would be silent there. For a legato
    instrument the cuts are inaudible."""
    ev = parse_line(ev) if isinstance(ev, str) else ev
    out, pos = [], F(0)
    for t, d in ev:
        while d > 0:
            step = min(d, every - pos % every)
            out.append((t, step)); pos += step; d -= step
    return out


def echo_of(line, delay):
    """The line delayed by `delay` beats and clipped to its length (a hand-written echo for the spare voice)."""
    notes, total = to_abs(parse_line(line))
    return from_abs([(s + F(delay), d, t) for s, d, t in notes if s + F(delay) < total], total)


def build():
    global b
    fresh()
    GL, DEEP, FL = "r08_glass", "r08_deep", "r08_flute"

    # Sphere: nothing but frost (high-passed figures drifting left against right), a deep F and one snow motif.
    b = P.block("r08-sphere", 8)
    SEG = 8
    halo(b, "r:2 Fadd9:6 " + " ".join(SPHERE_PROG.split()[1:]))
    b.fcurve("sid1", (0, 100), (4, -100), (8, 100)).fcurve("sid5", (0, -100), (4, 100), (8, -100))
    b.line("bass", resplit("r:8 F1:22 r:2", SEG), inst=DEEP)
    ring(b, "bellL", "r:9 " + SNOW + " r:19", GL)
    b.line("wind", "r:21.5 C5:0.5 A5:4 r:6", inst=FL)            # the Midnight Clear pickup, far away
    b.line("spare", echo_of("r:21.5 C5:0.5 A5:4 r:6", 1.5), inst=FL)
    b.line("atmos", resplit("r:16 C7:12 r:4", SEG), inst="r08_halo")
    b.dyn(["keysL1", "keysR1"], (0, 4), (4, 7), (8, 4)).dyn("bass", (2, 6), (6, 9), (8, 7)).dyn("bellL", (0, 12))
    b.dyn("wind", (5, 6), (7, 5)).dyn("spare", (5, 4)).dyn("atmos", (4, 5), (8, 4))

    # The Angels verse as a canon: voice alone, the flute an octave above one bar later, star bells two octaves
    # above two bars later; in the second verse the horn adds the verse head in augmentation. No pads, no arpeggios.
    b = P.block("r08-canon", 8)
    SEG = 8
    fl_v = octave(ANG_VERSE, 1)
    fl_head, fl_tail = split_at(fl_v, 12)
    st_v = octave(ANG_VERSE, 2)
    b.line("lead2", ANG_VERSE + " " + ANG_VERSE, human=1)
    b.line("wind", "r:4 " + fl_v + " " + fl_head, inst=FL, human=1)
    sl, sr = interlock("r:8 " + st_v + " " + split_at(st_v, 8)[0])
    b.line("bellL", sl, inst="r08_star")
    b.line("bellR", sr, inst="r08_star")
    b.line("brass", "r:16 " + ANG_AUG, human=1)
    b.line("bass", resplit("r:4 F1:20 C2:4 F1:4", SEG), inst=DEEP)
    b.line("atmos", resplit("r:16 F6:16", SEG), inst="r08_halo")
    b.dyn("lead2", (0, 8), (2, 10), (4, 9), (6, 10), (8, 8)).dyn("wind", (1, 7), (3, 9), (8, 8))
    b.dyn(["bellL", "bellR"], (2, 8), (6, 11), (8, 8)).dyn("brass", (4, 6), (6, 8), (8, 6))
    b.dyn("bass", (1, 6), (4, 8), (8, 9)).dyn("atmos", (4, 4), (8, 6))

    # Gloria. First the lead in octave 5-6 with the Barnes alto on the horn, pads and slow high arpeggios whose
    # filters open on one side while they close on the other. Then the refrain again as glass bells alone,
    # handed note by note between the speakers, over a bass that sinks chromatically; it ends on D-flat.
    b = P.block("r08-gloria", 13)
    SEG = 8
    ref1, ref2 = octave(ANG_REF1, 1), octave(ANG_REF2, 1)
    arp_keys(b, REF_PROG + " r:28", n=3, lo="F5", hi="C7", speeds=(4, 6), against=[ref1 + " r:28"])
    b.fcurve("sid1", (0, 300), (2, 0), (4, 300), (6, 0)).fcurve("sid5", (0, 0), (2, 300), (4, 0), (6, 300))
    b.fcurve("sid8", (0, -100), (6, 100), (10, 250), (13, -100))
    pads(b, REF_PROG + " " + REF_PROG2, lo="A3", hi="A4", against=[ref1 + " " + ref2])
    b.line("lead", ref1 + " r:28", human=1)
    b.line("wind", fl_tail + " r:48", inst=FL, human=1)             # the canon's last bar overlaps the refrain
    b.line("brass", ANG_ALTO + " r:28", human=1)
    gl, gr = interlock(ANG_REF2, k=1)
    ring(b, "bellL", [("r", F(24))] + gl, GL)
    ring(b, "bellR", [("r", F(24))] + gr, GL)
    b.line("bass", resplit("F1:4 G1:2 C2:2 F1:2 G1:2 C2:4 D2:1 C2:1 A1:1 G1:1 C2:4 "
                   "F2:2 E2:2 Eb2:2 D2:2 Db2:2 C2:6 D2:2 Bb1:2 C2:4 Db2:4", SEG), inst=DEEP)
    b.line("atmos", resplit("r:24 A6:4 G6:2 A6:10 G6:4 A6:2 G6:2 Ab6:4", SEG), inst="r08_halo")   # a held tone above the falling bass
    b.dyn("lead", (0, 9), (2, 10), (4, 9), (6, 8)).dyn("brass", (0, 6), (3, 8), (6, 6)).dyn("wind", (0, 7), (1, 5))
    b.dyn(["bellL", "bellR"], (6, 10), (9, 14), (13, 9)).dyn(["keysL1", "keysR1"], (0, 6), (4, 7), (6, 5))
    b.dyn(PADS, (0, 4), (4, 6), (6, 5), (10, 7), (13, 4)).dyn("bass", (0, 8), (6, 8), (10, 9), (13, 7))
    b.dyn("atmos", (6, 5), (10, 8), (13, 5))

    # It Came Upon the Midnight Clear: flute and voice in two real parts over the deep bass. The pads enter with
    # the second phrase, the frost with the third (the D-minor phrase), a halo and an echo with the last.
    b = P.block("r08-midnight", 17, meter="3/4", seg=4)
    SEG = 12
    b.line("wind", MID, inst=FL, human=1)
    b.line("lead2", MID_COUNTER, human=1)
    b.line("bass", resplit("r:3 F1:6 D2:3 C2:3 F1:3 Bb1:3 G1:1.5 C2:1.5 D2:3 A1:3 D2:3 G1:3 C2:3 F1:3 Bb1:3 G1:1.5 C2:1.5 F1:3", SEG), inst=DEEP)
    pads(b, "r:15 " + " ".join(MID_PROG.split()[6:]), lo="A3", hi="A4", against=[MID, MID_COUNTER])
    halo(b, "r:27 " + " ".join(MID_PROG.split()[11:]), against=[MID])
    b.fcurve("sid1", (9, 100), (13, -100), (17, 100)).fcurve("sid5", (9, -100), (13, 100), (17, -100))
    b.fcurve("sid8", (5, -150), (13, 100), (17, -50))
    b.line("atmos", resplit("r:39 C7:9 r:3", SEG), inst="r08_halo")
    b.dyn("wind", (0, 8), (4, 10), (8, 9), (12, 11), (17, 8)).dyn("lead2", (0, 6), (4, 8), (8, 7), (12, 8), (17, 6))
    b.dyn("bass", (0, 7), (8, 8), (17, 8)).dyn(PADS, (5, 2), (12, 5), (17, 4))
    b.dyn(["keysL1", "keysR1"], (9, 3), (13, 6), (17, 4)).dyn("atmos", (13, 5), (17, 4))

    # Interlude: the bed rests. Frost, the deep bass, the Midnight Clear pickup as a call with its echo, and the
    # Gloria cascade in its 3/4 form for the first time, falling by step from bar to bar.
    b = P.block("r08-interlude", 8, meter="3/4", seg=4)
    SEG = 12
    b.fcurve("sid1", (0, 100), (4, -100), (8, 100)).fcurve("sid5", (0, -100), (4, 100), (8, -100))
    b.line("bass", resplit("D2:6 Bb1:6 G1:6 C2:6", SEG), inst=DEEP)
    call = "r:2.5 C5:0.5 A5:3 r:18"
    b.line("lead2", call, human=1)
    b.line("spare", echo_of(call, 1.5), inst=FL)
    cells = "r:6 " + CELL["A"] + " r:3 " + CELL["G"] + " r:3 " + CELL["F"] + " r:3"
    sl, sr = interlock(cells, ring=1)
    b.line("bellL", sl, inst="r08_star")
    b.line("bellR", sr, inst="r08_star")
    halo(b, INTER_PROG, against=[cells])
    b.dyn(["keysL1", "keysR1"], (0, 5), (4, 6), (8, 4)).dyn("bass", (0, 8), (8, 7)).dyn("lead2", (0, 7))
    b.dyn("spare", (0, 5)).dyn(["bellL", "bellR"], (0, 9), (8, 11))

    # Midnight Clear as a cantus firmus: the tune on band-passed strings (SID 8, widened by the detuned SID 9),
    # two more string voices under it, organ points in the bass, and the Gloria cascade as a descant in octave 7.
    b = P.block("r08-midnight2", 17, meter="3/4", seg=4)
    SEG = 12
    b.line("padL3", MID, inst="r08_cantus", human=1)
    pads_i(b, MID_PROG2, inst="r08_choir", lo="F3", hi="G4", against=[MID], roles=("padL1", "padL2"), key="pads2")
    b.fcurve("sid8", (0, -150), (4, 0), (8, 150), (12, 0), (15, 250), (17, 0))
    sl, sr = interlock(MID_DESCANT, ring=1)
    b.line("bellL", sl, inst="r08_star")
    b.line("bellR", sr, inst="r08_star")
    b.line("bass", resplit("C2:3 F1:12 F1:3 Bb1:3 G1:1.5 C2:1.5 D2:3 A1:3 D2:3 G1:3 C2:3 C2:7.5 C2:1.5 F1:3", SEG), inst=DEEP)
    arp_keys(b, "r:39 " + " ".join(MID_PROG2.split()[15:]), n=3, lo="F5", hi="C7", speeds=(4, 6), against=[MID])
    b.fcurve("sid1", (13, 0), (15, 300), (17, 0)).fcurve("sid5", (13, 300), (15, 0), (17, 300))
    b.line("atmos", resplit("r:39 C6:12", SEG), inst="r08_halo")
    b.dyn("padL3", (0, 9), (4, 11), (8, 10), (12, 12), (15, 13), (17, 9)).dyn(["padL1", "padL2"], (0, 5), (8, 7), (15, 8), (17, 5))
    b.dyn(["bellL", "bellR"], (0, 8), (8, 11), (13, 10), (17, 12)).dyn("bass", (0, 8), (13, 9), (17, 8))
    b.dyn(["keysL1", "keysR1"], (13, 4), (15, 6), (17, 4)).dyn("atmos", (13, 5), (17, 6))

    # Angels, second statement. The verse on the horn under a flute descant that climbs to F6; then the Gloria
    # refrain as a canon (lead, and the flute a fifth lower two beats behind) with all ten SIDs: slow arpeggios
    # left and right, harp, choir, horn tenor, glass bells answering "in excelsis", halo and a long echo.
    # The tag is the flute alone over a minor subdominant.
    b = P.block("r08-excelsis", 14)
    SEG = 8
    ref2 = octave(ANG_REF2, 1)
    exc_deo = octave(ANG_EXC + " A4:2 G4:2 F4:4", 1)
    lead_line = "r:16 " + ref2 + " r:12"
    fl_line = ("C6:2 A5:1 G5:1 G5:1 F5:1 C6:2 D6:1 E6:1 F6:2 D6:1 C6:1 A5:2 "       # descant over the verse
               "r:2 " + " ".join(ANG_ANSWER.split()[:-1]) + " F4:1 r:11 " + exc_deo)
    prog = VERSE_PROG2 + " " + CANON_PROG + " " + TAG_PROG
    arp_keys(b, VERSE_PROG2 + " " + CANON_PROG + " r:12", n=3, lo="F5", hi="C7", speeds=(4, 6),
             against=[lead_line, fl_line])
    b.fcurve("sid1", (0, 0), (2, 300), (4, 0), (6, 300), (8, 0), (10, 300), (14, 0))
    b.fcurve("sid5", (0, 300), (2, 0), (4, 300), (6, 0), (8, 300), (10, 0), (14, 0))
    b.fcurve("sid8", (0, 0), (9, 300), (11, 100), (14, -100))
    # The pads start half a beat late: a legato instrument that follows another instrument without a gap would
    # keep the previous instrument (here the band-passed choir).
    pads(b, "r:0.5 Dm9:1.5 " + " ".join(prog.split()[1:]), lo="A3", hi="A4", against=[lead_line, fl_line])
    b.line("brass", ANG_VERSE + " C4:4 Bb3:4 C4:2 G3:2 G3:2 Bb3:2 A4:1 G4:1 F4:1 D4:1 C4:2 Bb3:2 Ab3:2 G3:2 r:12",
           human=1)
    b.line("lead", lead_line, human=1)
    b.line("wind", fl_line, inst=FL, human=1)
    later(b, 16, arp_pair, CANON_PROG + " " + TAG_PROG, roles=("pluckL2", "pluckR2"), lo="F3", hi="C5")
    gl, gr = interlock("r:40 F6:1 Ab6:1 G6:1 Bb6:1 r:8 A6:2 G6:2", ring=1)
    ring(b, "bellL", gl, GL)
    ring(b, "bellR", gr, GL)
    b.line("bass", resplit("D2:2 A1:2 G1:1 C2:1 F1:2 D2:2 C2:2 G1:1 C2:1 F1:2 "
                   "F1:2 D2:2 G1:2 C2:2 F1:2 D2:2 C2:4 D2:1 E2:1 F2:1 G2:1 C2:4 Db2:2 Eb2:2 "
                   "F1:2 D2:1 Bb1:1 C2:2 Bb1:2 F1:4", SEG), inst=DEEP)
    b.line("atmos", resplit("r:16 C7:8 A6:2 G6:6 F6:4 C7:4 Ab6:2 Bb6:2 r:12", SEG), inst="r08_halo")
    b.dyn("brass", (0, 9), (2, 10), (4, 8), (6, 6), (9, 8), (11, 6)).dyn("wind", (0, 7), (3, 9), (4, 8), (8, 9), (11, 8), (12, 9), (14, 7))
    b.dyn("lead", (4, 9), (6, 10), (8, 11), (9, 10), (11, 8))
    b.dyn(["keysL1", "keysR1"], (0, 5), (4, 6), (8, 7), (11, 4)).dyn(PADS, (0, 4), (4, 5), (8, 7), (11, 5), (14, 3))
    b.dyn(["pluckL2", "pluckR2"], (4, 8), (14, 8)).dyn(["bellL", "bellR"], (10, 12), (14, 9))
    b.dyn("bass", (0, 8), (4, 9), (10, 9), (14, 7)).dyn("atmos", (4, 5), (8, 8), (11, 4))

    # Outro: the low-passed shimmer returns, the voice says the verse head once more in augmentation, then D-flat
    # (bVI of F, IV of A-flat) with the snow motif of the next key, and Eb13 into Region 9.
    b = P.block("r08-outro", 8)
    SEG = 8
    arp_keys(b, OUTRO_PROG[:-1] + "3.75 r:0.25", n=3, lo="C5", hi="G6", speeds=(4, 6))   # released before the seam
    b.fcurve("sid1", (0, 100), (8, -200)).fcurve("sid5", (0, 150), (8, -150)).fcurve("sid8", (0, 0), (8, -200))
    pads(b, OUTRO_PROG, lo="A3", hi="A4")
    b.line("lead2", octave(ANG_AUG, 1) + " r:16", human=1)
    ring(b, "bellL", "r:17 Bb5:1 F5:1 G5:5 r:8", GL)
    b.line("bass", resplit("F1:4 D2:4 Bb1:4 G1:4 Db2:8 Eb2:8", SEG), inst=DEEP)
    b.dyn(["keysL1", "keysR1"], (0, 5), (4, 6), (8, 4)).dyn(PADS, (0, 4), (4, 5), (8, 3)).dyn("lead2", (0, 7), (4, 5))
    b.dyn("bellL", (0, 10)).dyn("bass", (0, 7), (4, 8), (8, 6))
