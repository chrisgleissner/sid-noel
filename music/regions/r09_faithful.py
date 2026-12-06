"""Region 9: Faithful. A cathedral organ hymn, then a lullaby duet, A-flat, 75 BPM (40 frames per beat): broad 4/4,
then 3/4.

The organ is built from SID voices the way a real organ is built from ranks of pipes. The pedal has a 32-foot rank
(a pure triangle two octaves below the written bass, down to A-flat 0, about 26 Hz) and a 16-foot rank (a square
through a closed low-pass on SID 4). The manual has an 8-foot diapason (three square voices on SIDs 3, 5 and 7, their
widths breathing slowly), a 4-foot octave rank on SIDs 1 and 5, and a mixture:
the chord with its octave and twelfth played as a one-frame arpeggio, which the ear hears as one bright timbre.

The congregation answers the organ: a left choir (SIDs 2 and 3, square voices) and a right choir (SIDs 6 and 7,
sawtooth voices), each with soprano, alto and tenor. The organ gives out the first line of Adeste Fideles; the left
choir sings the second; the right choir sings the third with the left choir entering two beats behind it, an
octave lower (a canon). In the refrain the three "O come, let us adore Him" grow by harmony, not volume: the
first on the tonic, the second on F minor, the third falls onto F-flat major (the flat sixth; the moment to look
up) and climbs through G-flat back to A-flat, with both choirs together and their sopranos and altos crossing.
The second verse adds a reed descant. Then Away in a Manger, in 3/4 at 62.5 BPM, as a quiet organ trio: an
8-foot flute has the tune, a 4-foot flute moves against it, and the 16-foot pedal walks. The region ends on A-flat 7, the dominant of Region 10's D-flat. See NOTES-r09.md.

Revision 5 (docs/briefs/recompose-traditional.md): plain hymnal harmony throughout (triads and sevenths; the
F-flat of the refrain is the one colour chord), and Away in a Manger harmonised as in a hymnal.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, delayed, split_at, inner_voices, held_arp  # noqa: F401
from instruments import inst, pwm, fenv, vib, breath

FPB9 = 40
FPB9_TRIO = 48     # the organ trio at 62.5 BPM (no other region pairs 3/4 with 48)

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain carols in A-flat, quarter note = 1 beat.

# O Come, All Ye Faithful (Adeste Fideles, J. F. Wade). Bar 0 holds the pickup.
ADESTE = ("r:3 Ab4:1 "
          "Ab4:2 Eb4:1 Ab4:1 Bb4:2 Eb4:2 C5:1 Bb4:1 C5:1 Db5:1 C5:2 Bb4:1 Ab4:1 "
          "Ab4:2 G4:1 F4:1 G4:1 Ab4:1 Bb4:1 C5:1 G4:2 F4:1.5 Eb4:0.5 Eb4:4 "
          "Eb5:2 Db5:1 C5:1 Db5:2 C5:2 Bb4:1 C5:1 Ab4:1 Bb4:1 G4:2 Eb4:1 Ab4:1 "
          "Ab4:1 G4:1 Ab4:1 Bb4:1 Ab4:2 Eb4:1 C5:1 C5:1 Bb4:1 C5:1 Db5:1 C5:2 Bb4:1 C5:1 "
          "Db5:1 C5:1 Bb4:1 Ab4:1 G4:2 Ab4:1 Db5:1 C5:2 Bb4:1.5 Ab4:0.5 Ab4:4")
A_VERSE, _rest = split_at(ADESTE, 36)       # pickup bar and bars 1-8: up to "triumphant"
A_BEHOLD, A_REFRAIN = split_at(_rest, 16)   # "come and behold him"; then the refrain (32 beats)
L1, L2 = split_at(A_VERSE, 20)               # organ line (with the pickup bar) and "joyful and triumphant"

# Away in a Manger (W. J. Kirkpatrick, "Cradle Song", 1895), A-flat, 3/4. Bar 0 holds the pickup.
MANGER = ("r:2 Eb4:1 "
          "Ab4:1 Ab4:1 Bb4:0.5 C5:0.5 Ab4:1 Ab4:1 C5:0.5 Db5:0.5 Eb5:1 Eb5:1 F5:1 Db5:2 Bb4:0.5 C5:0.5 "
          "Db5:1 Db5:1 Eb5:1 C5:1 C5:1 Ab4:0.5 C5:0.5 Bb4:1 F4:1 Ab4:1 G4:2 Eb4:1 "
          "Ab4:1 Ab4:1 Bb4:0.5 C5:0.5 Ab4:1 Ab4:1 C5:0.5 Db5:0.5 Eb5:1 Eb5:1 F5:1 Db5:2 Bb4:0.5 C5:0.5 "
          "Db5:1 Db5:1 Eb5:1 C5:1 C5:1 Ab4:0.5 C5:0.5 Bb4:1 F4:1 G4:1 Ab4:3")          # 51 beats

PRELUDE = "Ab:8 Db/Ab:8 Eb7/Ab:8 Ab:8"
VERSE = ("Ab:4 Ab:2 Db/Ab:2 Eb:4 Ab/C:2 Db:2 Ab/Eb:2 Eb7:2 Fm:2 C7/E:2 Eb/G:2 Ab:2 Eb/Bb:2 Bb7:2 Eb:4 "
         "Ab/Eb:2 Eb7:2 Db:2 Ab/C:2 Bbm7:2 Fm7:2 Eb:2 Eb7:2")
VERSE2 = ("Ab:4 Fm7:2 Db/Ab:2 Eb/G:4 Ab/C:2 Dbmaj7:2 Ab/Eb:2 Eb7:2 Fm:2 Db/F:2 Eb/G:2 Fm7/Ab:2 Eb/Bb:2 Bb7:2 "
          "Eb:4 Cm7/Eb:2 Eb7:2 Bbm7/Db:2 Ab/C:2 Bbm7:2 Fm7:2 Eb:2 Eb7:2")
# The three "adore Him": on the tonic, on F minor, and falling onto F-flat (bVI), then G-flat (bVII) to A-flat.
REFRAIN = ("Ab:2 Db/Ab:1 Ab:1 Ab:2 Eb/G:1 Ab/C:1 "
           "Fm:1 Bbm7:1 Fm:1 Dbmaj7:1 Fm/C:2 Eb/G:1 Fm/Ab:1 "
           "Dbmaj7:1 Ab/C:1 Bbm7:1 Fm7/Ab:1 Eb:2 Fb:2 "
           "Gbmaj7#11:2 Gb6:1.5 Ab:4.5")
INTERLUDE = "Ab:4 Db:4 Bbm7:4 Ab/Eb:4 Db:4 Eb7sus4:2 Eb7:2"
LULL = ("Ab:3 Eb7:3 Eb7:3 "
        "Ab:3 Ab:3 Ab/Eb:2 Db:1 Db:3 Db:2 Eb7:1 Ab:3 Bbm:2 Eb7sus4:1 Eb:3 "
        "Ab:3 Ab:3 Ab/Eb:2 Db:1 Db:3 Db:2 Eb7:1 Ab:3 Bbm:1 Eb7:2 Ab:3")
LULL2 = ("Eb7:3 Ab:3 Fm:3 Ab/Eb:2 Db/F:1 Bbm7:3 Db:2 Eb7:1 Fm:3 Bbm:2 Eb7sus4:1 Eb7:3 "
         "Ab:3 Fm:3 Ab/Eb:2 Db/F:1 Bbm7:3 Bbm:2 Eb7:1 Fm:3 Bbm:2 Eb7:1 Ab:3")

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Pedal 16' (SID 4 channel 1): a square through a closed low-pass; pedal 32' (channel 2): a pure triangle.
    "r09_ped16": inst("pulse", [5, 0, 15, 9], pw=0.5, filt=fenv("230Hz", 4, "lowpass")),
    "r09_ped32": inst("triangle", [6, 0, 15, 9]),
    # Diapason 8' (SIDs 3, 5 and 7, a square breathing slowly between 44 and 50 % width); octave 4' (SIDs 1 and
    # 5); a mixture (one-frame arpeggio).
    "r09_diapason": inst("pulse", [4, 0, 15, 8], pw=0.5, filt=fenv("1100Hz", 2, "lowpass")) if FULL_TEXTURES
    else inst("pulse", [4, 0, 15, 8], pulse=pwm(0.44, 0.5, 300, reset=False)),
    "r09_octave": inst("triangle", [4, 0, 15, 8], filt=fenv("3200Hz", 1, "lowpass")),
    "r09_mixture": inst("pulse", [4, 0, 15, 8], pw=0.25),
    # Reed (SID 6 channel 3): a trumpet stop, sawtooth through a resonant low-pass.
    "r09_reed": inst("sawtooth", [3, 6, 13, 7], filt=fenv("1500Hz", 9, "lowpass")),
    # The congregation: left square voices, right sawtooth voices, each with a breath and no vibrato (plain
    # voices, unlike Region 7's singers).
    "r09_congL": inst("pulse", [5, 6, 12, 8], pulse=pwm(0.36, 0.5, 120, start=0.42), table=breath("pulse", "+24")),
    "r09_congR": inst("sawtooth", [6, 6, 11, 8], table=breath("saw", "+24")),
    # The trio stops: an 8-foot flute (a soft triangle, no vibrato: an organ pipe does not waver) and a 4-foot
    # flute (a narrow pulse through SID 1's low-pass, an octave above the alto range).
    "r09_flute8": inst("triangle", [3, 0, 15, 7]),
    "r09_flute4": inst("pulse", [3, 0, 14, 7], pw=0.3, filt=fenv("1800Hz", 2, "lowpass")),
})

# The manual's three diapason voices (SIDs 3, 5 and 7). With the diapason on padL1-3 (and their unison partners)
# the SIDWave player mistimed and mistuned keysL1 in the verse and refrain render windows (2026-12-05).
MANUAL = ("padL1", "padL2", "padL3") if FULL_TEXTURES else ("lead2", "keysR3", "vib")
CHOIR = {"L": ("pluckL1", "bellL", "pluckL2", "r09_congL"), "R": ("pluckR1", "bellR", "pluckR2", "r09_congR")}


def organ(b, prog, total, ped=True, mixture=True, against=(), manual=None):
    """The organ: pedal 16' and 32', the diapason (three voices on `manual`), the octave rank and the mixture."""
    if ped:
        b.line("bass", bass_line(prog, 32, inst="r09_ped16"))
        b.line("kick", bass_line(prog, 20, inst="r09_ped32"))
    av = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else None
    v = voiced(prog, 3, "Eb3", "Eb4", key="manual", avoid=av)
    for j, role in enumerate(manual or MANUAL):
        b.line(role, " ".join(f"r:{d}" if nts is None else f"{name(nts[j])}@r09_diapason:{d}" for s, d, nts in v))
    b.line("keysL1", " ".join(f"r:{d}" if nts is None else f"{name(nts[0] + 12)}@r09_octave:{d}" for s, d, nts in v))
    b.line("keysR1", " ".join(f"r:{d}" if nts is None else f"{name(nts[2] + 12)}@r09_octave:{d}" for s, d, nts in v))
    if mixture:
        b.line("keysL3", " ".join(f"r:{d}" if nts is None else
                                  held_arp([name(n) for n in (nts[0] + 24, nts[2] + 24, nts[0] + 31)], d, speed=1, inst="r09_mixture")
                                  for s, d, nts in v))


def choir(b, side, tune, prog, total, at=0, key=None, low=None):
    """One choir (soprano, alto, tenor) singing `tune` (placed at `at`) in four-part harmony with the pedal."""
    s_role, a_role, t_role, ins = CHOIR[side]
    alto, tenor = inner_voices(prog, 2, "Eb3", "Db5", against=[tune] + ([low] if low else []), key=key or side)
    b.line(s_role, with_inst(place(total, (at, tune)), ins))
    b.line(a_role, with_inst(place(total, (at, alto)), ins))
    b.line(t_role, with_inst(place(total, (at, tenor)), ins))


def _range(prog, a, e):
    out, pos = [], F(0)
    for t in prog.split():
        d = F(t.rsplit(":", 1)[1])
        if a <= pos < e:
            out.append(t)
        pos += d
    return " ".join(out)


def build():
    # Prelude, 8 bars: the pedal enters alone at 32 feet, then 16; the manual and the mixture build the chord.
    b = P.block("f-prelude", 8, seg=2, fpb=FPB9)
    b.line("kick", "Ab0:32", inst="r09_ped32")
    b.line("bass", "r:8 Ab1:24", inst="r09_ped16")
    organ(b, PRELUDE, 32, ped=False)
    b.dyn("kick", (0, 8), (4, 12), (8, 12)).dyn("bass", (2, 9), (8, 12)).dyn(list(MANUAL), (0, 5), (8, 9))
    b.dyn(["keysL1", "keysR1"], (2, 6), (8, 10)).dyn("keysL3", (4, 4), (8, 8))
    b.fcurve("sid4", (0, -100), (8, 0))
    if FULL_TEXTURES:
        b.fcurve("sid8", (0, -200), (8, 0))

    for k, (prog, name_) in enumerate(((VERSE, "f-verse1"), (VERSE2, "f-verse2"))):
        # Verse, 13 bars: organ line 1; the left choir answers with line 2; the right choir sings line 3, the
        # left choir in canon two beats later an octave down. Verse 2 adds the reed descant.
        b = P.block(name_, 13, seg=2, fpb=FPB9)
        right = place(52, (36, A_BEHOLD))
        canon = cut(delayed(octave(right, -1), 2, 0, 52), 46) + " r:6"     # "come and behold him" only
        organ(b, prog, 52, against=[A_VERSE + " " + A_BEHOLD, canon])
        b.line("lead", with_inst(L1 + " r:32", "r09_diapason"))
        low = bass_line(prog, 32)
        choir(b, "L", L2, _range(prog, 20, 36), 52, at=20, key=f"vL{k}", low=_range(low, 20, 36))
        right = place(52, (36, A_BEHOLD))
        b.line("pluckR1", with_inst(right, "r09_congR"))
        alto, tenor = inner_voices(_range(prog, 36, 52), 2, "Eb3", "Db5", against=[A_BEHOLD], key=f"vR{k}")
        b.line("bellR", with_inst(place(52, (36, alto)), "r09_congR"))
        b.line("pluckR2", with_inst(place(52, (36, tenor)), "r09_congR"))
        b.line("wind", with_inst(canon, "r09_congL"))    # the left choir's canon
        if k == 1:
            desc = counter_line(prog, "Eb5", "Eb6", against=[L1, L2, A_BEHOLD], inst="r09_reed",
                                rhythm=[[4], [2], [2], [4], [2], [2], [2], [2], [2], [2], [2], [2], [2], [2], [4]])
            b.line("brass", desc)
            b.dyn("brass", (0, 9), (13, 11))
        b.dyn(list(MANUAL), (0, 9), (13, 9)).dyn(["keysL1", "keysR1"], (0, 9), (13, 9))
        b.dyn("keysL3", (0, 7), (13, 8)).dyn("lead", (0, 11), (5, 10))
        b.dyn(["pluckL1", "bellL", "pluckL2"], (0, 10), (13, 11)).dyn(["pluckR1", "bellR", "pluckR2"], (8, 10), (13, 11))
        b.dyn("bass", (0, 12), (13, 12)).dyn("kick", (0, 11), (13, 12))

        # Refrain, 8 bars: adore I (left), adore II (right, entering over the left's last note), adore III (both,
        # crossing), Christ the Lord (everyone).
        b = P.block(f"f-adore{k + 1}", 8, seg=2, fpb=FPB9)
        organ(b, REFRAIN, 32, against=[A_REFRAIN])
        r1, rest = split_at(A_REFRAIN, 8)
        r2, rest = split_at(rest, 8)
        r3 = rest
        lowr = bass_line(REFRAIN, 32)
        alto, tenor = inner_voices(REFRAIN, 2, "Eb3", "Db5", against=[A_REFRAIN, lowr], key=f"adore{k}")
        A, T_ = (lambda a, e: _range_line(alto, a, e)), (lambda a, e: _range_line(tenor, a, e))
        # adore I: the left choir; adore II: the right choir; adore III and Christ the Lord: both, the left
        # soprano and alto crossing (the left alto takes the tune, the left soprano the alto line)
        b.line("pluckL1", with_inst(place(32, (0, r1), (16, A(16, 32))), "r09_congL"))
        b.line("bellL", with_inst(place(32, (0, A(0, 8)), (16, r3)), "r09_congL"))
        b.line("pluckL2", with_inst(place(32, (0, T_(0, 8)), (16, T_(16, 32))), "r09_congL"))
        b.line("pluckR1", with_inst(place(32, (8, r2 + " " + r3)), "r09_congR"))
        b.line("bellR", with_inst(place(32, (8, A(8, 32))), "r09_congR"))
        b.line("pluckR2", with_inst(place(32, (8, T_(8, 32))), "r09_congR"))
        b.dyn(list(MANUAL), (0, 9), (8, 10)).dyn(["keysL1", "keysR1"], (0, 9), (8, 11))
        b.dyn("keysL3", (0, 8), (4, 10), (8, 9)).dyn("bass", (0, 12), (8, 13)).dyn("kick", (0, 12), (8, 13))
        b.dyn(["pluckL1", "bellL", "pluckL2", "pluckR1", "bellR", "pluckR2"], (0, 11), (8, 12))
        b.fcurve("sid4", (0, 0), (6, 100), (8, 0))
        if FULL_TEXTURES:
            b.fcurve("sid8", (0, 0), (6, 200), (8, 100))

    # Interlude, 6 bars: the organ alone, the F-flat once more; the stops close one by one.
    b = P.block("f-interlude", 6, seg=2, fpb=FPB9)
    organ(b, INTERLUDE, 24)
    b.dyn(list(MANUAL), (0, 9), (6, 6)).dyn(["keysL1", "keysR1"], (0, 9), (3, 3)).dyn("keysL3", (0, 8), (2, 2))
    b.dyn("bass", (0, 11), (6, 9)).dyn("kick", (0, 12), (6, 8))
    if FULL_TEXTURES:
        b.fcurve("sid8", (0, 100), (6, -200))

    # Organ trio, 3/4, 19 + 21 bars: Away in a Manger on a quiet 8-foot flute stop, a 4-foot flute line moving
    # against it (SID 1), and a 16-foot pedal that walks (two notes to the bar) instead of holding. The organ
    # stays present to the end of the region.
    lul = [("f-cradle1", 19, "r:6 " + MANGER, LULL, 57),
           ("f-cradle2", 21, MANGER + " F5:3 Db5:3 Eb5:6", LULL2 + " Db:3 Bbm7:3 Ab7sus4:3 Ab7:3", 63)]
    for nm, bars, tune, prog, total in lul:
        b = P.block(nm, bars, meter="3/4", seg=2, fpb=FPB9_TRIO)
        b.line("lead", with_inst(tune, "r09_flute8"))
        items = progression(prog)
        walk = []
        for sym, d in items:
            walk.append([d] if d < 3 else [F(d) - 1, 1])
        ped = counter_line(prog, "Ab1", "Eb3", against=[tune], rhythm=walk, prefer=(0, 7, 3, 4))
        b.line("bass", with_inst(ped, "r09_ped16"))
        b.line("kick", with_inst(octave(ped, -1), "r09_ped32"))           # the 32-foot rank doubles the walk
        flute4 = counter_line(prog, "Eb4", "Eb5", against=[tune, ped], rhythm=[[F(d) / 2, F(d) / 2] if d >= 3 else [d]
                                                                                 for _, d in items])
        b.line("keysL1", with_inst(flute4, "r09_flute4"))
        b.dyn("lead", (0, 10), (bars, 10)).dyn("keysL1", (0, 8), (bars, 8)).dyn("bass", (0, 11), (bars, 10))
        b.dyn("kick", (0, 9), (bars, 8))
        b.fcurve("sid1", (0, 0), (bars, 50)).fcurve("sid4", (0, 0), (bars, 30))


def _range_line(line, a, e):
    """The notes of a line between beats a and e (whole notes only); empty for a == e."""
    out, pos = [], F(0)
    for t in line.split():
        d = F(t.rsplit(":", 1)[1])
        if a <= pos and pos + d <= e:
            out.append(t)
        pos += d
    return " ".join(out)


def _merge(total, *lines):
    notes = []
    for ln in lines:
        notes += to_abs(parse_line(ln))[0]
    return " ".join(f"{t}:{d}" for t, d in from_abs(notes, F(total)))
