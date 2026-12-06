"""Region 10: Return. A pedal-point lullaby and a music box, D-flat, 68.2 BPM (44 frames per beat), 3/4 lilt.

The cycle's last region is one long D-flat. A sub pedal (a triangle on D-flat 1 through a closed low-pass) holds
while Silent Night is sung by a soft voice with its two echoes, left and right, over chords that keep the D-flat
in the bass and colour it with added tones (sixth, ninth, major seventh). A music box answers each phrase: a
ring-modulated triangle whose modulator sits an octave and a fifth above, so the tone is metallic but nearly in
tune, like a comb of steel teeth.

The second verse moves the bass at last: the descending scale that opens Joy to the World, at a quarter of its
speed, walks down an octave from D-flat 2 under Silent Night (the moment to look up), and the soft pulse choir
on SIDs 5 and 6 takes the inner voices. Then the music box plays the Jingle Bells head alone, slowing, and stops in the
middle of the thought on A-flat sus4, which the first chord of Region 1 resolves. See NOTES-r10.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, INSTRUMENTS, place, octave, with_inst, augment, counter_line, inner_voices  # noqa: F401
from instruments import inst, pwm, pw_sweep, fenv, vib

FPB10 = 44
M = "3/4"

# ---------------------------------------------------------------------------------------------------------------------
# Material: public-domain melodies in D-flat, quarter note = 1 beat.

# Silent Night (Gruber, 1818) in D-flat, 3/4 (72 beats with the final held bar).
SN_MEL = ("Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 C5:3 Db5:2 Db5:1 Ab4:3 "
          "Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Bb4:2 Bb4:1 Db5:1.5 C5:0.5 Bb4:1 "
          "Ab4:1.5 Bb4:0.5 Ab4:1 F4:3 Eb5:2 Eb5:1 Gb5:1.5 Eb5:0.5 C5:1 Db5:3 F5:3 Db5:1.5 Ab4:0.5 F4:1 "
          "Ab4:1.5 Gb4:0.5 Eb4:1 Db4:3 ~:3")
SN = SN_MEL.replace(" ~:3", "")[:-len("Db4:3")] + "Db4:6"       # the last note held through the final bar
# Joy to the World (Handel arr. Mason, 1839), first two phrases.
JOY = "Db5:2 C5:1.5 Bb4:0.5 Ab4:3 Gb4:1 F4:2 Eb4:2 Db4:3 Ab4:1 Bb4:3 Bb4:1 C5:3 C5:1 Db5:8"
SCALE = "Db5:2 C5:1.5 Bb4:0.5 Ab4:3 Gb4:1 F4:2 Eb4:2 Db4:3"      # its first phrase: the falling scale (15 beats)
# Jingle Bells (Pierpont, 1857), the head, in D-flat.
JB_HEAD = "F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1 Ab5:1 Db5:1.5 Eb5:0.5 F5:4"

SN_PROG = ("Dbmaj9:3 Bbm9:3 Gbmaj9:3 Dbmaj9/F:3 Ab9sus4:3 Ab13:3 Gbmaj7#11:3 Fm7:3 "
           "Gbmaj9:3 Ebm9:3 Dbmaj9/Ab:3 Bbm9:3 Gbmaj7#11:3 Ebm11:3 Fm7:3 Bbm9:3 "
           "Ab9sus4:3 Ab13:3 Gbmaj9:3 Dbmaj9/F:3 Ebm9:3 Ab13sus4:3 Gbmaj7#11:3 Dbmaj9:3")
# Verse 1 over the D-flat pedal: the same chords with D-flat underneath (added-tone colours on the tonic).
PEDAL_PROG = " ".join(f"{t.rsplit(':', 1)[0].split('/')[0]}/Db:{t.rsplit(':', 1)[1]}" for t in SN_PROG.split())
PEDAL_PROG = PEDAL_PROG.replace("Dbmaj9/Db", "Dbmaj9")
# Verse 2: one chord per note of the walking bass (Db2, then Db C Bb Ab Gb F Eb Db, 12 8 6 2 12 4 8 8 12 beats).
WALK_PROG = "Dbmaj9:12 Dbmaj9:8 Dbmaj9/C:6 Bbm9:2 Ab9sus4:6 Ab13:6 Gbmaj7#11:4 Dbmaj9/F:8 Ebm9:8 Dbmaj9:12"
WALK_RHYTHM = [[6, 6], [4, 4], [3, 3], [2], [3, 3], [3, 3], [4], [4, 4], [4, 4], [6, 6]]
INTRO = "Db69:6 Dbmaj9:6"
BOX = "Dbmaj9:6 Gbmaj9/Db:6 Dbmaj9:6 Ab9sus4:6"

# ---------------------------------------------------------------------------------------------------------------------
# Instruments (this region only)

INSTRUMENTS.update({
    # Sub pedal (SID 4 channel 1): a triangle through a closed low-pass.
    "r10_sub": inst("triangle", [8, 0, 15, 12], filt=fenv("200Hz", 2, "lowpass")),
    # The walking bass of verse 2: a pulse through a resonant low-pass that SID 4's curve opens note by note.
    "r10_walk": inst("pulse", [6, 0, 15, 10], pw=0.3, filt=fenv("160Hz", 12, "lowpass")),
    # The singer: a soft square with a slow vibrato (the echoes left and right follow it).
    "r10_voice": inst("pulse", [5, 6, 12, 9], pulse=pwm(0.42, 0.5, 220, start=0.46), vibrato=vib(0.1, 4.6, 40, 40)),
    # Added tones (SIDs 1 and 5, which also filter the echoes): quiet triangles through a soft low-pass.
    "r10_glow": inst("triangle", [9, 0, 13, 11], filt=fenv("900Hz", 3, "lowpass")),
    # The comb: a hard-synced pulse pluck. One noise frame (the tooth is struck), then a pulse
    # synced to a silent master at the played pitch, its own oscillator a twelfth (or an octave) above, so the
    # tooth sounds at the master's pitch with a metallic formant; the width opens from narrow to square.
    "r10_comb": inst("pulse", [1, 9, 0, 9], pulse=pw_sweep(0.12, 0.5, 90),
                     table=[{"wave": "noise", "note": "+0", "frames": 1}, {"wave": "pulse", "note": "+0", "sync": True}]),
    "r10_mod": inst("triangle", [0, 0, 0, 0], table=[{"wave": "none"}]),
    # The soft pulse choir (SIDs 5 and 6, low-pass).
    "r10_choir": inst("pulse", [8, 5, 11, 10], pulse=pwm(0.3, 0.48, 180, start=0.38, reset=False), filt=fenv("800Hz", 2, "lowpass")),
})


def box(b, role, mod_role, line):
    """The comb on `role`: the silent master on `mod_role` plays the line, the synced pulse a twelfth above
    (an octave for the highest notes)."""
    b.line(mod_role, with_inst(line, "r10_mod"))
    up = " ".join(t if t.startswith("r:") else
                  f"{name(midi(t.rsplit(':', 1)[0]) + (19 if midi(t.rsplit(':', 1)[0]) + 19 <= 95 else 12))}:{t.rsplit(':', 1)[1]}"
                  for t in line.split())
    b.line(role, with_inst(up, "r10_comb"))


def build():
    # Intro, 4 bars: the pedal and the music box alone (the box plays the first two notes of the tune, Ab Bb Ab).
    b = P.block("r-intro", 4, meter=M, seg=2, fpb=FPB10)
    b.line("bass", "Db1:12", inst="r10_sub")
    box(b, "bellL", "pluckL1", "r:3 Ab5:1.5 Bb5:0.5 Ab5:1 F5:6")
    b.line("keysL1", "r:3 Ab3:9", inst="r10_glow")
    b.line("keysR1", "r:6 Eb4:6", inst="r10_glow")
    b.dyn("bass", (0, 8), (4, 11)).dyn("bellL", (1, 9), (4, 8)).dyn(["keysL1", "keysR1"], (1, 5), (4, 7))

    # Verse 1, 24 bars, over the pedal: the singer and her echoes; the added tones; the box answers each phrase.
    b = P.block("r-silent1", 24, meter=M, seg=3, fpb=FPB10)
    b.line("lead", with_inst(SN, "r10_voice"))
    b.line("bass", "Db1:72", inst="r10_sub")
    glow_l, glow_r = inner_voices(PEDAL_PROG, 2, "F3", "Eb4", against=[SN], key="glow")
    b.line("keysL1", with_inst(glow_l, "r10_glow"))
    b.line("keysR1", with_inst(glow_r, "r10_glow"))
    answer = counter_line(PEDAL_PROG, "Ab5", "F6", against=[SN, glow_l, glow_r], inst=None,
                          rhythm=[[3], [1.5, 1.5]] * 12)
    # the box answers only where the singer holds or rests (bars 2, 4, 6, ...)
    box(b, "bellR", "pluckR1", _gaps(answer, SN))
    b.dyn("lead", (0, 11), (24, 11)).dyn("bass", (0, 11), (24, 11)).dyn(["keysL1", "keysR1"], (0, 7), (24, 8))
    b.dyn("bellR", (0, 8), (24, 9))
    b.fcurve("sid1", (0, 0), (24, 60)).fcurve("sid5", (0, 0), (24, 60))

    # Verse 2, 24 bars: the falling scale of Joy to the World, at a quarter of its speed, walks the bass down
    # an octave (D-flat 2 to D-flat 1) on a resonant pulse whose low-pass SID 4 opens step by step; the chords
    # are new (Db, Db/C, Bbm, Ab, Gbmaj7, Db/F, Ebm7, Db). The comb takes Silent Night in broken thirds an octave
    # up; the singer leaves the tune and sings a descant above it; the soft choir takes the inner voices.
    b = P.block("r-silent2", 24, meter=M, seg=3, fpb=FPB10)
    walk = "Db2:12 " + octave(augment(SCALE, 4), -3)                       # 12 + 60 beats
    b.line("bass", with_inst(walk, "r10_walk"))
    prog = WALK_PROG
    tune = octave(SN, 1)
    box(b, "bellL", "pluckL1", _broken_thirds(tune))
    desc = counter_line(prog, "F5", "Db6", against=[tune, walk], rhythm=WALK_RHYTHM)
    # the descant on the lead with its echoes and the choir on SID 8 (padL1-2); with SIDWave 0.11.0 the descant
    # is on wind and the choir on SIDs 5 and 6, because that player mistuned the lead's left echo here
    sing, ch = ("lead", ("padL1", "padL2")) if FULL_TEXTURES else ("wind", ("keysR1", "brass"))
    b.line(sing, with_inst(desc, "r10_voice"))
    alto, tenor = inner_voices(prog, 2, "Db4", "Bb4", against=[tune, walk, desc], key="choir")
    b.line(ch[0], with_inst(tenor, "r10_choir"))
    b.line(ch[1], with_inst(alto, "r10_choir"))
    b.line("keysL1", with_inst(counter_line(prog, "F3", "Db4", against=[tune, walk, alto, tenor]), "r10_glow"))
    b.dyn(sing, (0, 9), (12, 11), (24, 10)).dyn("bass", (0, 10), (24, 12)).dyn(list(ch), (0, 7), (12, 9), (24, 8))
    b.dyn("keysL1", (0, 6), (24, 6)).dyn("bellL", (0, 10), (24, 10))
    for sid in (("sid8",) if FULL_TEXTURES else ("sid5", "sid6")):
        b.fcurve(sid, (0, -50), (12, 100), (24, 0))
    b.fcurve("sid4", (0, 0), (20, 600), (24, 150))

    # The music box alone, 8 bars: the Jingle Bells head, slowing (its last notes stretched), stopping on A-flat
    # sus4 with the pedal gone.
    b = P.block("r-box", 8, meter=M, seg=2, fpb=FPB10)
    head = "F5:1 F5:1 F5:2 F5:1 F5:1 F5:2 F5:1.5 Ab5:1.5 Db5:2 Eb5:1 Eb5:9 r:1"     # 24 beats; everything stops a beat before the loop
    box(b, "bellL", "pluckL1", head)
    b.line("bass", "Db1:12 Ab1:11 r:1", inst="r10_sub")
    b.line("keysL1", "Ab3:12 Ab3:11 r:1", inst="r10_glow")
    b.line("keysR1", "F4:12 Db4:11 r:1", inst="r10_glow")
    b.dyn("bellL", (0, 10), (8, 8)).dyn("bass", (0, 10), (8, 6)).dyn(["keysL1", "keysR1"], (0, 7), (8, 4))


def _gaps(answer, tune):
    """The answer's notes only where `tune` holds a note for 3 beats or more (after its first beat) or rests."""
    busy = []
    for s, d, t in to_abs(parse_line(tune))[0]:
        if t == "r":
            continue
        busy.append((s, s + (d if d < 3 else F(1))))
    out = []
    for s, d, t in to_abs(parse_line(answer))[0]:
        if t == "r" or any(a < s + d and s < e for a, e in busy):
            continue
        out.append((s, d, t))
    return " ".join(f"{t}:{d}" for t, d in from_abs(out, beats_of(answer)))


DB_SCALE = (1, 3, 5, 6, 8, 10, 0)


def _third_below(m):
    """The diatonic third below MIDI note m in D-flat major."""
    i = DB_SCALE.index(m % 12)
    t = DB_SCALE[(i - 2) % 7]
    return m - ((m % 12 - t) % 12)


def _broken_thirds(line):
    """Each note of `line` broken into eighths: the note, the diatonic third below, the note, ..."""
    out = []
    for t in line.split():
        n, d = t.rsplit(":", 1)
        d = F(d)
        if n == "r" or d <= F(1, 2):
            out.append(t)
            continue
        m = midi(n)
        k = int(d / F(1, 2))
        for i in range(k):
            out.append(f"{name(m if i % 2 == 0 else _third_below(m))}:0.5")
        if d - F(k, 2):
            out.append(f"{name(m)}:{d - F(k, 2)}")
    return " ".join(out)


def _over(prog, bass):
    """The chords of `prog` with the note of `bass` sounding at each chord's start as their bass."""
    notes = to_abs(parse_line(bass))[0]
    out, pos = [], F(0)
    for tok in prog.split():
        sym, d = tok.rsplit(":", 1)
        b = [t for s, dd, t in notes if s <= pos < s + dd]
        root = sym.split("/")[0]
        out.append(f"{root}/{b[0][:-1]}:{d}" if b else f"{root}:{d}")
        pos += F(d)
    return " ".join(out)
