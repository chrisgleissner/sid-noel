"""Region 9: Faithful. O Come, All Ye Faithful as a majestic chorale for every SID (one of the cycle's two great
climaxes), then Away in a Manger as tender chamber music; A-flat (release 1.0.2).

Adeste Fideles, 4/4 at 75 BPM (40 frames per beat). The organ is built from SID voices the way a real organ is built
from ranks of pipes: a 32-foot pedal (a pure triangle down to A-flat 0), a 16-foot pedal (a square through a closed
low-pass), an 8-foot diapason (three squares on SID 8), a 4-foot octave rank (SIDs 1 and 5) and a mixture (the chord
with its octave and twelfth as a one-frame arpeggio, heard as one bright timbre). The congregation answers in two
choirs, left (squares) and right (sawtooths): the organ gives out the first line, the left choir sings the second,
the right choir the third (in the second verse with the left choir in canon two beats behind); in each refrain the three "O come, let us
adore Him" grow by harmony (the tonic, F minor, then the fall onto F-flat, the flat sixth).
- Verse 1, small: the 8-foot diapason and the pedal, the left choir alone (verse and refrain).
- Verse 2: reharmonised; two trumpets (a rip up a fourth into every note, left and right) call fanfares into the
  pickup bar and into the held E-flat of "joyful and triumphant", and hold the last chord under the choirs.
- Verse 3, "Sing, choirs of angels": the climax. The tune also sounds an octave higher on a trompette-en-chamade
  stop (a square whose low-pass opens on every note) above everything; timpani mark the lines; the fanfares; the
  last refrain broadens, the F-flat arrives at full organ, a real choir "ooh" swells under "Christ the Lord".
Away in a Manger, 3/4 at 75 BPM, a chamber trio with harp: a flute (the tune), a clarinet's hand-written alto line
below it, a cello's own bass line sung legato, a harp plucking in eighths; a real harp note opens it. Then the
second half again with the voices exchanged (the clarinet has the tune, the flute floats above it, four levels
under), and an A-flat 7 for Region 10's D-flat. See NOTES-r09.md.
"""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, delayed, split_at, inner_voices, held_arp, cut  # noqa: F401
from idiom import slur
from instruments import inst, pwm, pw_sweep, fenv, vib, breath, grace
from trad import broken, drums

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

PRELUDE = "Ab:4 Db/Ab:4 Eb7/Ab:4 Ab:4"
# Away in a Manger, chamber trio: the hymnal's harmony with Fm7, Ab/C and Dbmaj7 colours.
AWAY_PROG = ("Eb7:3 Ab:3 Fm7:2 Bbm7:1 Ab/Eb:2 Db:1 Db:3 Db:2 Eb7:1 Ab/C:3 Bbm7:2 Eb7sus4:1 Eb7:3 "
             "Ab:3 Fm7:2 Bbm7:1 Ab/Eb:2 Db:1 Db:3 Db:2 Eb7:1 Ab/C:3 Bbm7:1 Eb7:2 Ab:3")
# The clarinet's alto line under the flute: long notes moving by step, a breath before the second half.
AWAY_ALTO = ("r:3 Eb4:3 Eb4:1.5 F4:1.5 Eb4:2 F4:1 F4:2 Ab4:1 F4:2 G4:1 Ab4:1.5 Eb4:1.5 Db4:2 Db4:1 Eb4:2 r:1 "
             "r:1 C4:2 C4:2 Db4:1 Eb4:2 F4:1 F4:3 F4:2 G4:1 Ab4:1.5 Eb4:1.5 Db4:1 Db4:2 C4:3")
# The cello's bass line, sung legato in two-bar slurs.
AWAY_CELLO = ("Eb3:3 ( Ab2:2 C3:1 F2:2 F3:1 ) ( Eb3:2 Db3:1 Db3:2 Bb2:1 ) ( Bb2:2 Eb3:1 C3:2 Ab2:1 ) ( Db3:2 Eb3:1 Eb2:2 G2:1 ) "
              "( Ab2:2 C3:1 F2:2 F3:1 ) ( Eb3:2 Db3:1 Db3:3 ) ( Bb2:2 Eb3:1 C3:2 Eb3:1 ) ( Db3:1 Eb3:2 ) Ab2:3")
VERSE = ("Ab:4 Ab:2 Db/Ab:2 Eb:4 Ab/C:1 Eb/G:1 Ab:1 Db:1 Ab/Eb:2 Eb7:2 Fm:2 C7/E:1 Fm:1 Eb/G:1 Ab:1 Ab:2 "
         "Eb/Bb:2 Bb7:2 Eb:4 Ab/Eb:2 Eb7:1 Ab:1 Db:2 Ab/C:2 Bbm7:1 Ab/C:1 Fm7:2 Eb:2 Eb7:2")
VERSE2 = ("Ab:4 Fm7:2 Db/Ab:2 Eb/G:4 Ab/C:1 Eb/G:1 Fm7:1 Db:1 Ab/Eb:2 Eb7:2 Fm:2 C7/E:1 Fm:1 Eb/G:1 Fm7/Ab:1 "
          "Fm7/Ab:2 Eb/Bb:2 Bb7:2 Eb:4 Cm7/Eb:2 Eb7:1 Ab:1 Bbm7/Db:2 Ab/C:2 Bbm7:1 Ab/C:1 Fm7:2 Eb:2 Eb7:2")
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
    # The choir voices on the filter owners' channels (SIDs 3 and 7) get an open low-pass of their own.
    "r09_congL_f": inst("pulse", [5, 6, 12, 8], pulse=pwm(0.36, 0.5, 120, start=0.42), table=breath("pulse", "+24"),
                        filt=fenv("3200Hz", 1, "lowpass")),
    "r09_congR_f": inst("sawtooth", [6, 6, 11, 8], table=breath("saw", "+24"), filt=fenv("2600Hz", 1, "lowpass")),
    # Trumpets (left SID 3 voice 3, right SID 7 voice 3, unfiltered): a rip up a fourth into every note.
    "r09_trumpet": inst("pulse", [2, 6, 11, 7], pulse=pw_sweep(0.48, 0.38, 24), table=grace("pulse", -5, 3)),
    # Trompette en chamade (SID 6 filter on channel 3): a square whose low-pass opens on every note, late vibrato.
    "r09_chamade": inst("pulse", [3, 6, 12, 8], pw=0.45, filt=fenv("700Hz", 5, "lowpass", (12, 20), (-2, 60)),
                        vibrato=vib(0.07, 5.0, 30, 30)),
    # Timpani (SID 7 voice 2): a noise frame, then a triangle falling a fourth onto the note.
    "r09_timp": inst("triangle", [1, 9, 0, 9], table=[{"wave": "noise", "note": "C5", "frames": 1},
                                                     {"wave": "tri", "note": "+5", "slide_to": "+0", "frames": 4},
                                                     {"wave": "tri", "note": "+0"}], hr=("test", 2)),
    # --- Away in a Manger: the chamber trio ---
    # Flute (left, SID 3 voice 3): a soft triangle, a slow late vibrato.
    "r09_aflute": inst("triangle", [4, 6, 12, 8], vibrato=vib(0.06, 4.8, 36, 40)),
    # Clarinet (right, SID 6 voice 1): a hollow square, slow attack.
    "r09_clar": inst("pulse", [4, 6, 11, 8], pw=0.5, vibrato=vib(0.05, 4.6, 40, 40)),
    # Cello (left, SID 2 filter on channel 3): a sawtooth under a warm low-pass, sung legato.
    "r09_cello": inst("sawtooth", [5, 6, 11, 8], filt=fenv("600Hz", 4, "lowpass", (4, 30), (-1, 60)),
                      vibrato=vib(0.07, 4.6, 36, 40)),
    # Harp (right, SID 7 filter): a plucked triangle under a closing low-pass.
    "r09_harp": inst("triangle", [0, 9, 2, 9], filt=fenv("2000Hz", 3, "lowpass", (-6, 40))),
})

# The manual's three diapason voices (SIDs 3, 5 and 7). With the diapason on padL1-3 (and their unison partners)
# the SIDWave player mistimed and mistuned keysL1 in the verse and refrain render windows (2026-12-05).
MANUAL = ("padL1", "padL2", "padL3") if FULL_TEXTURES else ("lead2", "keysR3", "vib")
CHOIR = {"L": ("pluckL1", "bellL", "pluckL2", "r09_congL"), "R": ("pluckR1", "bellR", "pluckR2", "r09_congR")}
OWNER_INST = {"pluckL2": "r09_congL_f", "pluckR2": "r09_congR_f"}      # the filter owners' channels


def organ(b, prog, total, ped=True, mixture=True, against=(), manual=None, upper=True):
    """The organ: pedal 16' and 32', the diapason (three voices on `manual`), the octave rank and the mixture."""
    if ped:
        b.line("bass", bass_line(prog, 32, inst="r09_ped16"))
        b.line("kick", bass_line(prog, 20, inst="r09_ped32"))
    av = sounding_per_chord(prog, [parse_line(a) for a in against]) if against else None
    v = voiced(prog, 3, "Eb3", "Eb4", key="manual", avoid=av)
    for j, role in enumerate(manual or MANUAL):
        b.line(role, " ".join(f"r:{d}" if nts is None else f"{name(nts[j])}@r09_diapason:{d}" for s, d, nts in v))
    if not upper:       # the first verse and refrain: the 8-foot diapason and the pedal only
        return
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
    b.line(t_role, with_inst(place(total, (at, tenor)), OWNER_INST.get(t_role, ins)))


def _range(prog, a, e):
    out, pos = [], F(0)
    for t in prog.split():
        d = F(t.rsplit(":", 1)[1])
        if a <= pos < e:
            out.append(t)
        pos += d
    return " ".join(out)


def _fanfares(b, at_end=True):
    """Two trumpets: a call into the pickup bar (right), one into the held E-flat of "joyful and triumphant" (left),
    and the last chord of the verse held under the choirs."""
    b.line("vib", place(52, (0, "Eb5:0.5 Eb5:0.5 Ab5:1 C5:1"), (44, "Ab4:2 Bb4:2") if at_end else (52, "")), inst="r09_trumpet")
    b.line("lead2", place(52, (32, "Bb4:0.5 Bb4:0.5 Eb5:1 G4:1 Bb4:1")), inst="r09_trumpet")


def _verse(k, prog):
    """Verse k (13 bars): organ line 1; the left choir answers with line 2; the right choir sings line 3, the left
    choir in canon two beats later an octave down (verse 2 only)."""
    b = P.block(f"f-verse{k}", 13, seg=2, fpb=FPB9)
    right = place(52, (36, A_BEHOLD))
    canon = cut(delayed(octave(right, -1), 2, 0, 52), 44) + " r:8"     # "come and behold him" only
    organ(b, prog, 52, against=[A_VERSE + " " + A_BEHOLD] + ([canon] if k == 2 else []), upper=k > 1)
    b.line("lead", with_inst(L1 + " r:32", "r09_diapason"))
    low = bass_line(prog, 32)
    if k == 1:      # small: one choir (left) sings lines 2 and 3
        choir(b, "L", L2 + " " + A_BEHOLD, _range(prog, 20, 52), 52, at=20, key="vL1", low=_range(low, 20, 52))
    else:
        choir(b, "L", L2, _range(prog, 20, 36), 52, at=20, key=f"vL{k}", low=_range(low, 20, 36))
        b.line("pluckR1", with_inst(right, "r09_congR"))
        alto, tenor = inner_voices(_range(prog, 36, 52), 2, "Eb3", "Db5", against=[A_BEHOLD], key=f"vR{k}")
        b.line("bellR", with_inst(place(52, (36, alto)), "r09_congR"))
        b.line("pluckR2", with_inst(place(52, (36, tenor)), "r09_congR_f"))
    if k == 2:      # the left choir's canon, in the second verse only
        b.line("wind", with_inst(canon, "r09_congL"))
    if k >= 2:
        _fanfares(b)
        b.dyn(["vib", "lead2"], (0, 10), (13, 10 + (k == 3)))
    if k == 3:
        b.line("brass", with_inst(octave(ADESTE, 1)[: 0] + octave(A_VERSE + " " + A_BEHOLD, 1), "r09_chamade"))
        b.line("percR", place(52, (4, "Ab2:1"), (20, "Eb2:1"), (36, "Eb2:1"), (48, "Eb2:1")), inst="r09_timp")
        b.dyn("brass", (0, 12), (13, 13)).dyn("percR", (0, 10))
    lv = k - 1
    b.dyn(list(MANUAL), (0, 8 + lv), (13, 8 + lv)).dyn(["keysL1", "keysR1"], (0, 6 + lv), (13, 6 + lv))
    b.dyn("keysL3", (0, 5 + lv), (13, 6 + lv)).dyn("lead", (0, 11), (5, 10))
    cl = 8 if k == 1 else 10
    b.dyn(["pluckL1", "bellL", "pluckL2"], (0, cl), (13, cl + 1)).dyn(["pluckR1", "bellR", "pluckR2"], (8, 10), (13, 11))
    b.dyn("wind", (8, 9), (13, 10))
    b.dyn("bass", (0, 11 + (k == 3)), (13, 12)).dyn("kick", (0, 11), (13, 12))
    if k == 3:
        b.fcurve("sid8", (0, 60), (13, 120))


def _adore(k):
    """Refrain (8 bars): adore I (left), adore II (right, entering over the left's last note), adore III (both,
    crossing), Christ the Lord (everyone)."""
    b = P.block(f"f-adore{k}", 8, seg=2, fpb=FPB9)
    organ(b, REFRAIN, 32, against=[A_REFRAIN], upper=k > 1)
    r1, rest = split_at(A_REFRAIN, 8)
    r2, rest = split_at(rest, 8)
    r3 = rest
    lowr = bass_line(REFRAIN, 32)
    alto, tenor = inner_voices(REFRAIN, 2, "Eb3", "Db5", against=[A_REFRAIN, lowr], key=f"adore{k}")
    A, T_ = (lambda a, e: _range_line(alto, a, e)), (lambda a, e: _range_line(tenor, a, e))
    if k == 1:      # small: the left choir alone sings the whole refrain
        b.line("pluckL1", with_inst(A_REFRAIN, "r09_congL"))
        b.line("bellL", with_inst(alto, "r09_congL"))
        b.line("pluckL2", with_inst(tenor, "r09_congL_f"))
    else:
        b.line("pluckL1", with_inst(place(32, (0, r1), (16, A(16, 32))), "r09_congL"))
        b.line("bellL", with_inst(place(32, (0, A(0, 8)), (16, r3)), "r09_congL"))
        b.line("pluckL2", with_inst(place(32, (0, T_(0, 8)), (16, T_(16, 32))), "r09_congL_f"))
        b.line("pluckR1", with_inst(place(32, (8, r2 + " " + r3)), "r09_congR"))
        b.line("bellR", with_inst(place(32, (8, A(8, 32))), "r09_congR"))
        b.line("pluckR2", with_inst(place(32, (8, T_(8, 32))), "r09_congR_f"))
    lv = k - 1
    if k >= 2:      # the trumpets hold the last chord under the choirs
        b.line("vib", place(32, (24, "Eb4:2 Db4:1.5 C4:4.5")), inst="r09_trumpet")
        b.line("lead2", place(32, (24, "Bb3:2 Bb3:1.5 Ab3:4.5")), inst="r09_trumpet")
        b.dyn(["vib", "lead2"], (6, 9 + (k == 3)), (8, 9 + (k == 3)))
    if k == 3:
        b.line("brass", with_inst(octave(A_REFRAIN, 1), "r09_chamade"))
        b.line("percR", place(32, (0, "Ab2:1"), (8, "Ab2:1"), (16, "Db2:1"), (20, "Eb2:1"), (24, "Eb2:0.5 Eb2:0.5 Eb2:0.5 Eb2:0.5"),
                              (28, "Ab2:1")), inst="r09_timp")
        b.dyn("brass", (0, 13), (8, 13)).dyn("percR", (0, 10), (8, 11))
        b.tempo((5, 44), (6, 48), (7, 52))
    b.dyn(list(MANUAL), (0, 8 + lv), (8, 9 + lv)).dyn(["keysL1", "keysR1"], (0, 6 + lv), (8, 8 + lv))
    b.dyn("keysL3", (0, 6 + lv), (4, 8 + lv), (8, 7 + lv)).dyn("bass", (0, 12), (8, 13)).dyn("kick", (0, 12), (8, 13))
    b.dyn(["pluckL1", "bellL", "pluckL2", "pluckR1", "bellR", "pluckR2"], *(((0, 8), (8, 9)) if k == 1 else ((0, 11), (8, 12))))
    b.fcurve("sid4", (0, 0), (6, 100), (8, 0))
    b.fcurve("sid8", (0, 0 + 60 * lv), (6, 200 + 40 * lv), (8, 100))


def build():
    # Prelude, 4 bars: the pedal enters at 32 feet, then 16; the manual and the mixture build the chord.
    b = P.block("f-prelude", 4, seg=2, fpb=FPB9)
    b.line("kick", "Ab0:16", inst="r09_ped32")
    b.line("bass", "r:4 Ab1:12", inst="r09_ped16")
    organ(b, PRELUDE, 16, ped=False)
    b.dyn("kick", (0, 8), (2, 12), (4, 12)).dyn("bass", (1, 9), (4, 12)).dyn(list(MANUAL), (0, 5), (4, 8))
    b.dyn(["keysL1", "keysR1"], (1, 4), (4, 7)).dyn("keysL3", (2, 3), (4, 6))
    b.fcurve("sid4", (0, -100), (4, 0)).fcurve("sid8", (0, -200), (4, 0))

    for k, prog in ((1, VERSE), (2, VERSE2), (3, VERSE2)):
        _verse(k, prog)
        _adore(k)

    # Afterglow, 2 bars: the 32-foot pedal alone holds A-flat; a real choir "ooh" swells and fades over it (the
    # breath before the lullaby).
    b = P.block("f-glow", 2, seg=2, fpb=FPB9)
    b.line("kick", "Ab0:7 r:1", inst="r09_ped32")
    b.dyn("kick", (0, 10), (2, 6))
    _sample(b, 0, "choir_ooh", 32, note=56, fade=300)
    _away()


def _away():
    """Away in a Manger: the trio with harp, then its second half with the voices exchanged; A-flat 7 at the end."""
    b = P.block("f-away-in", 2, meter="3/4", fpb=FPB9)
    b.line("pluckR2", broken("Ab:3 Eb7/G:3", [0, 1, 2, 1, 2, 1], "Ab3", "Eb4", unit=F(1, 2), key="ah", inst="r09_harp"))
    b.line("wind", "Ab2:6", inst="r09_cello")
    b.dyn("pluckR2", (0, 6)).dyn("wind", (0, 6), (2, 7))
    # SAMPLE HOOK: a real harp note (retuned to A-flat 3) opens the lullaby, alone with the harp and the cello.
    _sample(b, 0, "harp_ds4", 30, note=56)

    b = P.block("f-away1", 17, meter="3/4", seg=2, fpb=FPB9)
    b.line("lead2", MANGER, inst="r09_aflute")
    b.line("pluckR1", AWAY_ALTO, inst="r09_clar")
    b.line("wind", slur(AWAY_CELLO, "r09_cello"))
    b.line("pluckR2", broken(AWAY_PROG, [0, 1, 2, 1, 2, 1], "Ab3", "Eb4", unit=F(1, 2), key="ah", inst="r09_harp"))
    b.dyn("lead2", (0, 10), (8, 11), (17, 10)).dyn("pluckR1", (0, 7), (17, 7)).dyn("wind", (0, 8), (17, 8))
    b.dyn("pluckR2", (0, 5), (17, 5))
    b.tempo((16, 44))

    # The second half again (9 bars with its pickup), the voices exchanged; then two bars of A-flat 7.
    b = P.block("f-away2", 11, meter="3/4", seg=2, fpb=FPB9)
    half = "r:2 Eb4:1 " + split_at(MANGER, 27)[1]
    halfprog = "Eb7:3 " + split_at(AWAY_PROG, 27)[1]
    alto2 = split_at(AWAY_ALTO, 27)[1]
    b.line("pluckR1", half + " r:6", inst="r09_clar")
    b.line("lead2", "r:3 " + octave(alto2, 1) + " Gb5:5 r:1", inst="r09_aflute")
    b.line("wind", slur("Eb3:3 " + split_at(AWAY_CELLO.replace("( ", "").replace(" )", ""), 27)[1] + " ( Ab2:3 Gb2:3 )",
                        "r09_cello"))
    b.line("pluckR2", broken(halfprog + " Ab7:6", [0, 1, 2, 1, 2, 1], "Ab3", "Eb4", unit=F(1, 2), key="ah2",
                             inst="r09_harp"))
    b.dyn("pluckR1", (0, 10), (9, 10), (11, 8)).dyn("lead2", (0, 6), (9, 6), (11, 5)).dyn("wind", (0, 8), (11, 7))
    b.dyn("pluckR2", (0, 5), (11, 4))
    b.tempo((8, 44), (9, 48), (10, 52))


def _sample(b, beat, name_, vol, note=None, fade=None):
    """One sampler hit (optional enhancement; never a part)."""
    try:
        from digi import digi
    except ImportError:
        return
    digi(b, beat, name_, vol=vol, pan=8, note=note, fade=fade)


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
