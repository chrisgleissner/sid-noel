"""Region 10: Return. Silent Night in 3/4, Jingle Bells passed between instruments, Joy to the World, and an
outro over the Joy scale in the deep bass that leads back into Region 1 (D-flat). Approved v4 material; the
changes after the composition review are listed in NOTES-r10.md."""
from kit import *  # noqa: F401,F403
from kit import F, P, KEYS, PADS, st  # noqa: F401

from r01_embers import JB, JB_A, JB_B, JB_PROG, JOY, JOY_PROG, SN_MEL, SN_PROG

# Outro: not Region 1's intro progression (the loop would play it twice in a row). The bass walks down the Joy to
# the World scale, four beats per note, and stops on the dominant; the last four bars are Gb - Fm - Ebm - Gb/Ab.
OUTRO_PROG = "Dbmaj9:4 Abadd9/C:4 Bbm9:4 Dbmaj9/Ab:4 Gbmaj9:4 Fm9:4 Ebm9:4 Gbmaj9/Ab:4"
OUTRO_BASS = "r:0.5 Db2:3.5 C2:4 Bb1:4 Ab1:4 Gb1:4 F1:4 Eb1:4 Ab1:4"

# Region-local instruments for the two socket SIDs (optional layers) and the outro bass.
INSTRUMENTS["r10_halo"] = {
    "waveform": "pulse", "pulse_width": 0.5, "adsr": [11, 8, 10, 11], "legato": True, "hard_restart": {"frames": 0},
    "pulsetable": {"loop": 1, "steps": [{"set": 0.08}, {"add": 2, "frames": 120}, {"add": -2, "frames": 120}]},
    "vibrato": {"depth": 0.06, "rate": 3.5, "delay": 50, "fade": 80},
}
INSTRUMENTS["r10_air"] = {
    "waveform": "triangle", "adsr": [4, 6, 12, 9], "vibrato": {"depth": 0.12, "rate": 5, "delay": 20, "fade": 30},
}
INSTRUMENTS["r10_deep"] = {
    "waveform": "triangle", "adsr": [5, 0, 15, 10], "legato": True, "hard_restart": {"frames": 2, "test": True},
    "filtertable": [{"cutoff": "1200Hz", "resonance": 2, "type": "lowpass"}],
}
# SID 10, Silent Night: a slow line of held notes far above the voice, from the second half on.
SN_HALO = "r:24 Bb5:6 Ab5:6 Bb5:6 Ab5:6 Bb5:3 C6:3 Ab5:12 F5:6"


def resplit(line, every):
    """Cut every note at multiples of `every` beats (the section length): the renderer builds each window from one
    section of pre-roll, so a note that began two sections earlier would be silent there. Inaudible with legato."""
    out, pos = [], F(0)
    for tok in line.split():
        t, d = tok.split(":")
        d = F(d)
        while d > 0:
            step = min(d, every - pos % every)
            out.append((t, step)); pos += step; d -= step
    return out


def build():
    global b
    for k in ("keys", "keys_lines", "arp_keys", "sparkle", "pads", "arp"):   # same voicings alone and in the cycle
        st.pop(k, None)
    b = P.block("silent-night", 24, meter="3/4", seg=4)
    arp_pair(b, SN_PROG)
    arp_keys(b, SN_PROG, lo="Db4", hi="Bb5", n=3, speeds=(4, 3), against=[SN_MEL])
    b.fcurve("sid1", (0, -200), (20, 200), (24, -100)).fcurve("sid5", (0, -150), (16, 250), (24, -50)).fcurve("sid8", (0, -100), (20, 250), (24, 0))
    pads(b, SN_PROG, lo="Ab3", hi="Ab4", against=[SN_MEL])
    b.line("lead2", SN_MEL, human=1)
    b.line("bass", two_feel(SN_PROG, meter=3))
    b.line("bellL", "r:9 Eb6:0.5 Bb5:0.5 C6:2 r:60", human=1)   # the snow motif once (the seam from Region 9)
    b.line("atmos", resplit(SN_HALO, 12), inst="r10_halo")
    b.line("vib", "r:48 Eb6:2 Eb6:1 Gb6:1.5 Eb6:0.5 C6:1 Db6:3 F6:3 r:12", human=1)
    b.dyn("lead2", (0, 8), (8, 10), (16, 9), (20, 12), (24, 7)).dyn(PADS, (0, 4), (12, 8), (20, 10), (24, 5))
    b.dyn(["pluckL2", "pluckR1"], (0, 9), (12, 8), (20, 10), (24, 6)).dyn("vib", (16, 6), (20, 9), (24, 6))
    b.dyn(["keysL1", "keysR1"], (0, 5), (20, 8), (24, 5)).dyn("atmos", (8, 5), (20, 8), (24, 5))

    # Jingle Bells again, the melody passed between instruments: first half on the brass (right), second half on
    # the lead (centre), with a guide-tone counter-melody on the voice and the sparkle and ostinato layers.

    b = P.block("jingle2", 16)
    arp_keys(b, JB_PROG, against=[JB])
    sparkle(b, JB_PROG, against=[JB])
    ostinato(b, JB_PROG)
    b.fcurve("sid1", (0, 50), (12, 300), (16, 0)).fcurve("sid5", (0, 100), (12, 350), (16, 50)).fcurve("sid8", (0, 0), (12, 300), (16, 0))
    pads(b, JB_PROG, against=[JB])
    b.line("brass", octave(JB_A, -1) + " r:32", human=1)
    b.line("lead", "r:32 " + octave(JB_B, -1), human=1)
    b.line("lead2", guide_line(JB_PROG, "Bb3", "Gb4", against=octave(JB, -1)), human=1)
    b.line("bass", two_feel(JB_PROG))
    b.line("percR", "z:0.5 r:0.5 r:0.5 z:0.5 " * 32, human=1)       # review fix 3: half the shaker ...
    b.line("percL", "r:32 " + "r:1 w:1 r:1 w:1 " * 8)               # ... and no brushes in bars 1-8
    b.dyn("brass", (0, 9), (6, 11), (8, 9)).dyn("lead", (8, 10), (12, 12), (16, 9)).dyn("lead2", (0, 5), (12, 8), (16, 5))
    b.dyn(KEYS, (0, 8), (12, 10), (16, 8)).dyn(["pluckL1", "pluckR2"], (0, 5), (12, 8), (16, 6))
    b.dyn(["keysL3", "keysR3"], (0, 4), (12, 6), (16, 4)).dyn("percR", (0, 2), (12, 3), (16, 2)).dyn("percL", (8, 3), (12, 5), (16, 3))
    b.dyn(PADS, (0, 5), (12, 9), (16, 6))

    b = P.block("joy", 8)
    arp_keys(b, JOY_PROG, speeds=(2, 3), against=[JOY])
    sparkle(b, JOY_PROG, against=[JOY])
    b.fcurve("sid1", (0, 200), (8, -100)).fcurve("sid5", (0, 250), (8, -50)).fcurve("sid8", (0, 250), (8, -100))
    pads(b, JOY_PROG, against=[JOY])
    b.line("lead", JOY, human=1)
    b.line("lead2", octave(JOY, -1), human=2)
    b.line("bellR", "r:24 Db5:0.5 C5:0.5 Bb4:0.5 Ab4:0.5 Gb4:0.5 F4:0.5 Eb4:0.5 Db4:0.5 r:4", human=1)   # a reflection (K10)
    b.line("bass", two_feel(JOY_PROG, approach=0.2))
    b.dyn("lead", (0, 11), (4, 10), (6, 12), (8, 8)).dyn("lead2", (0, 7), (8, 6)).dyn(KEYS, (0, 9), (8, 7)).dyn(PADS, (0, 8), (8, 5))

    # Outro. No music box: Region 1's intro has it, and the loop must not play it twice. The Joy scale that the
    # bell has just played returns in the deep bass at an eighth of the speed; SID 10 remembers "Joy to the world".
    b = P.block("outro", 8)
    arp_keys(b, OUTRO_PROG, speeds=(3, 4))
    b.fcurve("sid1", (0, -100), (8, -300)).fcurve("sid5", (0, 0), (8, -250)).fcurve("sid8", (0, 0), (8, -300))
    pads(b, OUTRO_PROG)
    b.line("bellR", "r:22 Ab5:0.5 Bb5:0.5 C6:9", human=1)
    b.line("bass", OUTRO_BASS, inst="r10_deep")
    b.line("spare", "r:16 Db6:2 C6:1.5 Bb5:0.5 Ab5:4 r:8", inst="r10_air")
    b.line("atmos", resplit("r:4 Ab6:24 r:4", 8), inst="r10_halo")
    b.dyn(KEYS, (0, 8), (8, 6)).dyn(PADS, (0, 6), (8, 2)).dyn("bass", (0, 8), (6, 7), (8, 5))
    b.dyn("spare", (4, 5)).dyn("atmos", (1, 4), (5, 6), (8, 3))
