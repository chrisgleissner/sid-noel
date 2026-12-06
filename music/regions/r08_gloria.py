"""Region 8: Gloria. A still, airborne chorale, F major, 53.7 BPM (56 frames per beat), slow 4/4.

After the massed climax of Region 7 everything floats. There are no arpeggios, no drums and no bass below F2.
Every sound swells in (slow attacks), and the inner voices enter half a beat after the beat, so no chord is
struck: it appears. The only SID techniques are breath and air: triangles with a frame of noise at the start of
each note, pulse waves whose width drifts across the whole range, and a band-pass filter on SID 8 that swells
open and shut over every few seconds.

Angels We Have Heard on High is sung first as a four-part chorale whose inner voices form chains of
suspensions (each voice holds its note into the next chord, then falls a step: 7-6, 4-3, 9-8). Its Gloria
melisma, which falls a step every bar, is then sung as a prolation canon: the same line at its own speed, at
half speed and at quarter speed at once (the moment to look up: the slowest voice is still on its second note
when the fastest has finished). The verse returns in augmentation, motionless; the second refrain is
reharmonised; the outro turns to D-flat and stops on E-flat 13, the dominant of Region 9's A-flat.
See NOTES-r08.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, delayed, augment, inner_voices  # noqa: F401
from instruments import inst, pwm, fenv, vib, breath

FPB8 = 56

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melody (Angels We Have Heard on High, French traditional "Gloria"), F major, 4/4.
ANG_VERSE = "A4:1 A4:1 A4:1 C5:1 C5:1.5 Bb4:0.5 A4:2 A4:1 G4:1 A4:1 C5:1 A4:1.5 G4:0.5 F4:2"
ANG_MELISMA = ("C5:2 D5:0.5 C5:0.5 Bb4:0.5 A4:0.5 Bb4:2 C5:0.5 Bb4:0.5 A4:0.5 G4:0.5 "
               "A4:2 Bb4:0.5 A4:0.5 G4:0.5 F4:0.5 G4:1.5 C4:0.5 C4:2")
ANG_EXC = "F4:1 G4:1 A4:1 Bb4:1"                    # "in ex-cel-sis"
ANG_REF1 = ANG_MELISMA + " " + ANG_EXC + " A4:2 G4:2"            # first ending, 24 beats
ANG_REF2 = ANG_MELISMA + " " + ANG_EXC + " A4:2 G4:2 F4:4"       # second ending, 28 beats
ANG_AUG = "A3:2 A3:2 A3:2 C4:2 C4:3 Bb3:1 A3:4"                  # the verse head in augmentation (16 beats)

VERSE_PROG = ("F:2 Dm7:2 Bbmaj7:2 F/A:2 Fadd9:1 C/E:1 Dm7:1 Am7:1 Bbmaj7:1 C9sus4:1 F:2 "
              "Dm9:2 Bb69:2 Gm9:2 F/A:2 Dm7:1 C/E:1 F:1 Am7:1 Gm9:1 C13sus4:1 Fmaj9:2")
MEL_PROG = "Fmaj9:4 Gm9:4 Dm9:4 C9sus4:2 C:2"
REF1_PROG = MEL_PROG + " Dm7:2 Bbmaj7:2 F/C:2 C9sus4:1 C9:1"
REF2_PROG = MEL_PROG + " Dm7:2 Bbmaj7:2 F/C:2 C9sus4:1 C9:1 Fadd9:4"
MEL_PROG_B = "Dm9:4 Gm9:4 Fmaj9/A:4 Bbmaj9:2 C9sus4:2"
REF3_PROG = MEL_PROG_B + " Dm7:2 Bb69:2 F/C:2 C13sus4:1 C9:1"
REF4_PROG = MEL_PROG_B + " Dm7:2 Bb69:2 F/C:2 C13sus4:1 C9:1 Fmaj9:4"
AIR_PROG = "Fadd9:8 Bbmaj9/F:8 Fmaj9:8"
STILL_PROG = "Fmaj9:8 Dm9:8 Bbmaj9:8"
OUTRO_PROG = "Fmaj9:4 Dm9:4 Bb69:4 Gm9:4 Dbmaj9/F:4 Dbmaj9#11/F:4 Eb13sus4/G:4 Eb13/G:4"   # bVI of F = IV of Ab

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only): slow attacks, breath, drifting pulse widths, a swelling band-pass.

INSTRUMENTS.update({
    # Air voices (the tune, left and right): triangle with a breath of noise, a slow swell, a faint late vibrato.
    "r08_airL": inst("triangle", [7, 6, 12, 10], table=breath("tri", "+31"), vibrato=vib(0.06, 4.4, 60, 60)),
    "r08_airR": inst("triangle", [8, 6, 12, 10], table=breath("tri", "+29"), vibrato=vib(0.06, 4.1, 70, 60)),
    # Glass (descant, SID 3 and 7): a pulse whose width drifts from 10 % to 50 % and back over five seconds.
    "r08_glassL": inst("pulse", [9, 6, 11, 11], pulse=pwm(0.1, 0.5, 250, start=0.3, reset=False)),
    "r08_glassR": inst("pulse", [9, 6, 11, 11], pulse=pwm(0.12, 0.48, 210, start=0.2, reset=False)),
    # Choir (SID 8, all three voices through one band-pass that swells open and shut).
    "r08_choir": inst("pulse", [9, 5, 12, 11], pulse=pwm(0.3, 0.5, 160, start=0.4, reset=False),
                      filt=fenv("700Hz", 7, "bandpass", (2, 150), (-2, 150), loop=1)),
    # Low voice (SID 2 channel 3): a sawtooth through a gentle low-pass, never below F2.
    "r08_low": inst("sawtooth", [9, 6, 11, 10], filt=fenv("600Hz", 3, "lowpass")),
})


def suspend(line):
    """Turn a voice's step-wise falls onto long notes into suspensions: the previous note is held through the
    first half of the new one, then falls (7-6, 4-3, 9-8)."""
    toks = line.split()
    out = []
    for i, tok in enumerate(toks):
        n, d = tok.rsplit(":", 1)
        d = F(d)
        if out and n != "r":
            pn, pd = out[-1].rsplit(":", 1)
            if pn != "r" and 1 <= midi(pn) - midi(n) <= 2 and d >= 2:
                out[-1] = f"{pn}:{F(pd) + d / 2}"
                out.append(f"{n}:{d / 2}")
                continue
        out.append(f"{n}:{d}")
    return " ".join(out)


def chorale(b, tune, prog, key, total=None, s_inst="r08_airL"):
    """Tune on the air voice (left, with its double right an octave down), alto and tenor as suspension chains on
    the choir (entering half a beat late), the low voice on the bass of each chord."""
    total = total or beats_of(tune)
    b.line("bellL", with_inst(tune, s_inst))
    b.line("bellR", with_inst(octave(tune, -1), "r08_airR"))
    low = bass_line(prog, 41)
    alto, tenor = inner_voices(prog, 2, "C4", "F5", against=[tune, octave(tune, -1), low], key=key)
    b.line("padL1", with_inst(delayed(suspend(tenor), F(1, 2), 0, total), "r08_choir"))
    b.line("padL2", with_inst(delayed(suspend(alto), F(1, 2), 0, total), "r08_choir"))
    b.line("wind", with_inst(low, "r08_low"))


def build():
    # Air, 6 bars: three choir voices appear one by one, a bar apart, on the off-beat; no tune yet.
    b = P.block("g-air", 6, seg=2, fpb=FPB8)
    v = voiced(AIR_PROG, 3, "F4", "E5", key="air")
    lines = [" ".join(f"{name(nts[j])}:{d}" for sym, d, nts in v) for j in range(3)]
    for j, role in enumerate(("padL1", "padL2", "padL3")):
        b.line(role, with_inst(delayed(suspend(lines[j]), F(1, 2) + 4 * j, 0, 24), "r08_choir"))
    b.line("wind", "r:12.5 F2:11.5", inst="r08_low")
    b.dyn(["padL1", "padL2", "padL3"], (0, 6), (6, 9)).dyn("wind", (3, 6), (6, 8))
    b.fcurve("sid8", (0, -150), (6, 0))

    # Verse, 8 bars: the chorale, twice through the verse with different harmony.
    b = P.block("g-verse", 8, seg=2, fpb=FPB8)
    chorale(b, ANG_VERSE + " " + ANG_VERSE, VERSE_PROG, "verse")
    b.dyn(["bellL"], (0, 10), (8, 11)).dyn("bellR", (0, 8), (8, 9)).dyn(["padL1", "padL2"], (0, 8), (8, 9))
    b.dyn("wind", (0, 8), (8, 9))

    # Refrain I, 13 bars: "Gloria" twice; the glass descant joins on the second time (a third above the tune).
    b = P.block("g-ref1", 13, seg=2, fpb=FPB8)
    tune = ANG_REF1 + " " + ANG_REF2
    chorale(b, tune, REF1_PROG + " " + REF2_PROG, "ref1")
    desc = place(52, (24, _diatonic(ANG_MELISMA, 2) + " " + "A5:4 Bb5:2 C6:2 F5:4"))
    b.line("pluckL2", with_inst(desc, "r08_glassL"))
    b.dyn("bellL", (0, 11), (13, 12)).dyn("bellR", (0, 9), (13, 10)).dyn(["padL1", "padL2"], (0, 9), (13, 10))
    b.dyn("wind", (0, 9), (13, 10)).dyn("pluckL2", (6, 8), (13, 10))
    b.fcurve("sid8", (0, 0), (8, 120), (13, 0))

    # Prolation canon, 16 bars: the melisma at its own speed (four times, left air and right glass in turn), at
    # half speed (twice, on the choir, an octave down) and at quarter speed (once, the low voice, an octave down).
    b = P.block("g-prolation", 16, seg=2, fpb=FPB8)
    fast = ANG_MELISMA
    # the second statement enters half a beat after the section edge: entering on it, its first note came two
    # frames early in the full-cycle render (a splice there)
    b.line("bellL", with_inst(place(64, (0, fast), (F(65, 2), fast)), "r08_airL"))
    b.line("pluckR2", with_inst(place(64, (16, octave(fast, 1)), (48, octave(fast, 1))), "r08_glassR"))
    half = augment(octave(fast, -1), 2)
    b.line("padL1", with_inst(half + " " + half, "r08_choir"))
    slow = augment(octave(fast, -1), 4)
    b.line("wind", with_inst(_lift(slow, 41), "r08_low"))
    b.dyn("bellL", (0, 10), (16, 10)).dyn("pluckR2", (4, 8), (16, 9)).dyn("padL1", (0, 9), (16, 10))
    b.dyn("wind", (0, 9), (16, 10))
    b.fcurve("sid8", (0, 0), (16, 150))

    # Still, 6 bars: the verse head in augmentation on the choir; air voices hold; the band-pass swells.
    b = P.block("g-still", 6, seg=2, fpb=FPB8)
    b.line("padL1", with_inst(ANG_AUG + " r:8", "r08_choir"))
    held = voiced(STILL_PROG, 2, "C5", "C6", key="still")
    b.line("pluckL2", " ".join(f"{name(nts[0])}@r08_glassL:{d}" for s, d, nts in held))
    b.line("pluckR2", " ".join(f"{name(nts[1])}@r08_glassR:{d}" for s, d, nts in held))
    b.line("wind", "F2:8 D3:8 Bb2:8", inst="r08_low")
    b.dyn("padL1", (0, 10), (6, 8)).dyn(["pluckL2", "pluckR2"], (0, 8), (6, 7)).dyn("wind", (0, 8), (6, 7))
    b.fcurve("sid8", (0, 150), (3, 300), (6, 0))

    # Refrain II, 13 bars: reharmonised (D minor, B-flat 6/9); the glass descant on both sides.
    b = P.block("g-ref2", 13, seg=2, fpb=FPB8)
    chorale(b, ANG_REF1 + " " + ANG_REF2, REF3_PROG + " " + REF4_PROG, "ref2")
    b.line("pluckL2", with_inst(place(52, (0, _diatonic(ANG_MELISMA, 2))), "r08_glassL"))
    b.line("pluckR2", with_inst(place(52, (24, _diatonic(ANG_MELISMA, 4))), "r08_glassR"))
    b.dyn("bellL", (0, 11), (13, 11)).dyn("bellR", (0, 9), (13, 9)).dyn(["padL1", "padL2"], (0, 9), (13, 9))
    b.dyn("wind", (0, 9), (13, 9)).dyn(["pluckL2", "pluckR2"], (0, 8), (13, 9))

    # Outro, 8 bars: to D-flat and E-flat 13 (the dominant of A-flat); the tune's last phrase in augmentation.
    b = P.block("g-outro", 8, seg=2, fpb=FPB8)
    tune = "A4:4 F4:4 D5:4 Bb4:4 Ab4:4 F4:4 G4:8"
    b.line("bellL", with_inst(tune, "r08_airL"))
    low = bass_line(OUTRO_PROG, 41)
    alto, tenor = inner_voices(OUTRO_PROG, 2, "C4", "F5", against=[tune, low], key="outro")
    b.line("padL1", with_inst(delayed(tenor, F(1, 2), 0, 32), "r08_choir"))
    b.line("padL2", with_inst(delayed(alto, F(1, 2), 0, 32), "r08_choir"))
    b.line("wind", with_inst(low, "r08_low"))
    b.dyn("bellL", (0, 10), (8, 8)).dyn(["padL1", "padL2"], (0, 9), (8, 7)).dyn("wind", (0, 9), (8, 7))
    b.fcurve("sid8", (0, 0), (8, -100))


F_MAJOR = [65, 67, 69, 70, 72, 74, 76]


def _diatonic(line, k, scale=F_MAJOR):
    def f(m):
        oc, pc = divmod(m - scale[0], 12)
        deg = min(range(7), key=lambda i: abs((scale[i] - scale[0]) - pc))
        o2, d2 = divmod(deg + k, 7)
        return scale[d2] + 12 * (oc + o2)
    return " ".join(t if t.startswith("r:") else f"{name(f(midi(t.rsplit(':', 1)[0])))}:{t.rsplit(':', 1)[1]}"
                    for t in line.split())


def _lift(line, lowest):
    """Raise any note below `lowest` (MIDI) by octaves: nothing in this region sounds below F2."""
    out = []
    for t in line.split():
        n, d = t.rsplit(":", 1)
        if n != "r":
            m = midi(n)
            while m < lowest:
                m += 12
            n = name(m)
        out.append(f"{n}:{d}")
    return " ".join(out)
